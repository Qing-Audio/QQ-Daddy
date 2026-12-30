"""REAPER stores folder closes on the last child and receives as zero-based indices."""
import re

from mcp_mixdown import need
from parameter_model import number


def color(value):
    if value=='default':
        return 0
    need(type(value)==str and re.fullmatch('#[0-9A-Fa-f]{6}',value),'Use #RRGGBB or default')
    return 0x1000000 | int.from_bytes(bytes.fromhex(value[1:]),'little')


def display(value):
    return '#'+(value & 0xffffff).to_bytes(3,'little').hex().upper() if value & 0x1000000 else 'default'


def group_flags(doc,t):
    flags = [int(x) for x in doc.args(t,'GROUP_FLAGS',[])]
    return flags+[0]*max(0,2-len(flags))


def track_info(doc,t,depth):
    bus = doc.args(t,'ISBUS',[b'0',b'0'])
    need(len(bus)>=2,'Missing folder depth')
    delta = int(bus[1])
    flags = group_flags(doc,t)
    value = int(doc.args(t,'PEAKCOL',[b'0'])[0])
    return dict(depth=depth,folder_delta=delta,color=display(value),
                volume_groups=[n+1 for n in range(32) if flags[0] & flags[1] & (1<<n)])


def replace_field(line, n, value):
    span = list(re.finditer(rb'\S+',line))
    need(len(span)>n,'Invalid track field')
    return line[:span[n].start()]+str(value).encode('ascii')+line[span[n].end():]


def track_bytes(doc,t,spec,delta,mapping,nl):
    """Edit only layout fields. Keep the original track identity, FX and items intact."""
    rows = doc.lines[t.start:t.end+1]
    extra = []
    def set_field(key,*values):
        indices = t.fields.get(key,[])
        need(len(indices)<=1,'Ambiguous track field')
        if not indices:
            extra.append(doc.pad(t.start)+b'  '+key+b' '+b' '.join(str(x).encode('ascii') for x in values)+doc.nl)
            return
        i = indices[0]-t.start
        for n,value in enumerate(values,1):
            if n>=len(rows[i].split()):
                rows[i] = rows[i].rstrip()+b' '+str(value).encode('ascii')+doc.nl
            else:
                rows[i] = replace_field(rows[i],n,value)
    if delta or t.fields.get(b'ISBUS'):
        set_field(b'ISBUS',1 if delta>0 else 2 if delta<0 else 0,delta)
    if 'color' in spec:
        set_field(b'PEAKCOL',color(spec['color']))
    if 'volume_group' in spec:
        bit = 1 << (number(spec['volume_group'],1,32,True)-1)
        flags = group_flags(doc,t)
        set_field(b'GROUP_FLAGS',flags[0]|bit,flags[1]|bit)
    for i in t.fields.get(b'AUXRECV',[]):
        parts = doc.lines[i].split()
        need(len(parts)>1 and parts[1].isdigit() and int(parts[1]) in mapping,
             'Unknown receive source. Cannot remap track indices.')
        source = int(parts[1])
        if source!=mapping[source]:
            rows[i-t.start] = replace_field(doc.lines[i],1,mapping[source])
    rows[1:1] = extra
    data = b''.join(rows)
    return data if doc.nl==nl else data.replace(doc.nl,nl)
