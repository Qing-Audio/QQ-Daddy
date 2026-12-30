"""RPP point markers and regions. A region has two adjacent MARKER records."""
import re
from uuid import uuid4

from mcp_mixdown import need
from parameter_model import Row, number
from portable_projects import TEXT, encoded
from reaper_layout import color, display

_LINE = re.compile(rb'''[ \t]*MARKER\s+(\d+)\s+(\S+)\s+("[^"]*"|'[^']*'|\x60[^\x60]*\x60|[^"'\x60\s]+)'''
                   rb'[ \t]+(\d+)(?:[ \t]+(-?\d+))?([ \t][^\r\n]*)?\r?\n?')


def parse(line):
    match = _LINE.fullmatch(line)
    need(match,'Unsupported MARKER syntax')
    index,at,title,flags,rgb,_ = match.groups()
    if title[0] in (34,39,96):
        title = title[1:-1]
    return int(index), number(float(at),-1e9,1e9), title.decode('utf8'), int(flags), int(rgb or 0)


def index_markers(doc):
    lines = iter(doc.root.fields.get(b'MARKER',[]))
    entries = {}
    try:
        for i in lines:
            n,at,name,flags,rgb = parse(doc.lines[i])
            kind = 'region' if flags & 1 else 'marker'
            key = f'{kind}-{n}'
            need(key not in entries,'Ambiguous marker number')
            values = dict(number=n,position_seconds=at,name=name,color=display(rgb))
            if kind=='region':
                j = next(lines,None)
                need(j==i+1,'Missing region end')
                end_id,end,_,flag,_ = parse(doc.lines[j])
                need(end_id==n and flag&1 and end>at,'Invalid region end')
                values['end_seconds'] = end
            entries[key] = i,Row(key,'',kind,values,second=at)
    except (ValueError,OverflowError) as exc:
        doc.gap('markers',str(exc))
        return None
    for _,row in entries.values():
        doc.idx.add(row)
    return entries


def replace(line, values):
    m = _LINE.fullmatch(line)
    for group,value in sorted(values.items(),reverse=True):
        if m.start(group)==-1:
            pos = m.end(4)
            line = line[:pos]+b' '+value+line[pos:]
        else:
            line = line[:m.start(group)]+value+line[m.end(group):]
    return line


def markers(doc,q):
    from reaper_project import Document, decimal
    entries = doc.markers
    need(entries is not None,'Check unsupported marker entries in gaps')
    edits = q.get('edits')
    need(type(edits)==list and 1<=len(edits)<=2048,'Provide 1 to 2048 marker edits')
    expected = {k:r.values for k,(_,r) in entries.items()}
    next_id = max((v['number'] for v in expected.values()),default=0)+1
    at = max(doc.root.fields.get(b'MARKER',[]),default=-1)+1
    if not at:
        at = next((t.start for t in doc.track_ids.values()),doc.root.end)
    patches = []
    seen = set()
    fields = {'name','color','position_seconds','end_seconds'}
    for e in edits:
        need(type(e)==dict,'Expected a marker edit')
        add = e.get('action')=='add'
        if add:
            kind = e.get('kind')
            need(kind in ('marker','region') and e.keys()<=fields|{'action','kind'} and
                 {'name','position_seconds'}<=e.keys() and next_id<=2147483647,
                 'Use marker or region with name and position_seconds')
            n = next_id
            next_id += 1
            key = f'{kind}-{n}'
            v = dict(number=n,color='default')
        else:
            key = e.get('id')
            need(type(key)==str and key in entries and key not in seen,'Check marker/region id or repeated edit')
            seen.add(key)
            i,row = entries[key]
            kind = row.kind
            v = row.values.copy()
            if e.get('action')=='delete':
                need(set(e)=={'action','id'},'Delete requires id only')
                patches.append((i,i+(2 if kind=='region' else 1),b''))
                del expected[key]
                continue
            need(e.get('action')=='update' and e.keys()<=fields|{'action','id'} and bool(e.keys()&fields),
                 'Specify update and at least one marker field')
        v.update({k:e[k] for k in e.keys()&fields})
        start = number(v['position_seconds'],0,1e9)
        region = kind=='region'
        need(region==('end_seconds' in v),'Only a region requires end_seconds')
        if region:
            end = number(v['end_seconds'],0,1e9)
            need(end>start,'Region end must follow start')
        name = encoded(v['name'],TEXT,True)
        rgb = color(v['color'])
        v['color'] = display(rgb)
        expected[key] = v
        if add:
            prefix = b'  MARKER %d '%n
            tag = ('{'+str(uuid4()).upper()+'}').encode('ascii')
            data = prefix+decimal(start)+b' '+name+b' %d %d 1 R '%(region,rgb)+tag
            data += (b' 0 1' if region else b' 0 2')+doc.nl
            if region:
                data += prefix+decimal(end)+b' "" 1'+doc.nl
            patches.append((at,at,data))
        else:
            tokens = {}
            if 'name' in e:tokens[3] = name
            if 'position_seconds' in e:tokens[2] = decimal(start)
            if 'color' in e:tokens[5] = str(rgb).encode('ascii')
            patches.append((i,i+1,replace(doc.lines[i],tokens)))
            if 'end_seconds' in e:
                patches.append((i+1,i+2,replace(doc.lines[i+1],{2:decimal(end)})))
    raw = doc.patch(patches)
    saved = Document(raw)
    need(saved.markers is not None and {k:r.values for k,(_,r) in saved.markers.items()}==expected,
         'Marker or region readback failed')
    return raw,dict(edited_markers=len(edits))
