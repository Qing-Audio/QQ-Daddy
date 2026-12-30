"""Arrange a saved REAPER project. All IDs belong to the input fingerprint."""
from mcp_mixdown import need
from portable_projects import MAX_DOCUMENT
from reaper_markers import markers
from reaper_project import (Document, compose, decimal, destination, guid, local_rpp, publish,
                            read_project, sha, val)


def chunk(doc, block):
    return b''.join(doc.lines[block.start:block.end+1])


def new_material(doc, tracks):
    bpm = 120
    need(all(isinstance(s,dict) and type(s.get('items',[]))==list
             and all(type(i)==dict for i in s.get('items',[])) for s in tracks),'Invalid track or items')
    if any(item.get('type')=='midi' for track in tracks for item in track.get('items',[])):
        clock = doc.args(doc.root,'TEMPO',[b'120'])
        need(clock, 'Missing project tempo')
        bpm = val(float(clock[0]),1,1000)
        for env in doc.root.find(b'TEMPOENVEX'):
            need(not any(doc.lines[i].split()[:1]==[b'PT'] for i in range(env.start+1,env.end)),
                 'New MIDI items require a fixed tempo. Copy existing clips by seconds instead.')
    return compose(tracks,bpm)[1]


def tracks(doc,q):
    from reaper_layout import track_bytes
    specs = q.get('tracks')
    action = q.get('action')
    need(action in ('append','layout') and type(specs)==list and 1<=len(specs)<=4096,
         'Choose append or layout and provide tracks')
    old = list(doc.track_ids.values())
    need(len(doc.depths)==len(old) and doc.end_depth==0 and min(doc.depths,default=0)>=0,
         'Unknown or unbalanced folder layout')
    mapping = {}
    new_specs = []
    depths = []
    layout = {'depth','color','volume_group'}
    for i,s in enumerate(specs):
        need(type(s)==dict,'Expected track object')
        depth = val(s.get('depth',0),0,32,True)
        need(depth<=(depths[-1]+1 if depths else 0),'Invalid folder depth jump')
        depths.append(depth)
        if 'track' in s:
            key = s['track']
            need(action=='layout' and isinstance(key,str) and key in doc.track_ids and
                 s.keys()<=layout|{'track'},'Use track-N for an existing track in layout')
            index = int(key.split('-')[1])-1
            need(index not in mapping,'Repeated track')
            need('depth' in s or not any(doc.depths),'Specify depth for tracks with existing folders')
            mapping[index] = i
        else:
            new_specs.append({k:v for k,v in s.items() if k not in layout})
    need(action=='append' or len(mapping)==len(old),'Include every existing track exactly once')
    if new_specs:
        new = new_material(doc,new_specs)
        generated = iter(new.track_ids.values())
    arranged = []
    for s,depth,next_depth in zip(specs,depths,depths[1:]+[0]):
        owner,t = (doc,doc.track_ids[s['track']]) if 'track' in s else (new,next(generated))
        arranged.append(track_bytes(owner,t,s,next_depth-depth,mapping,doc.nl))
    # Out-of-track data (including extension blocks) stays in its original gaps.
    at = old[-1].end+1 if old else doc.root.end
    if action=='append':
        patches = [(at,at,b''.join(arranged))]
        expected = [chunk(doc,t) for t in old]+arranged
        depths = doc.depths+depths
    else:
        patches = [(t.start,t.end+1,data) for t,data in zip(old,arranged)]
        patches.append((at,at,b''.join(arranged[len(old):])))
        expected = arranged
    raw = doc.patch(patches)
    saved = Document(raw)
    need(saved.depths==depths and saved.end_depth==0 and
         [chunk(saved,t) for t in saved.track_ids.values()]==expected,'Track layout readback mismatch')
    return raw, dict(tracks_added=len(new_specs),tracks=len(saved.track_ids))


def place(doc, block, seconds, copy):
    lines = doc.lines[block.start:block.end+1]
    def put(i, data):
        lines[i-block.start] = doc.pad(i)+data+doc.nl if data else b''
    need(len(block.fields[b'POSITION'])==1, 'Expected a single item position')
    put(block.fields[b'POSITION'][0], b'POSITION '+decimal(val(seconds,0,1e9)))
    if copy:
        # Keep the media reference and event data, not pooled MIDI, group or take identities.
        need(len(block.children)==1 and block.children[0].name==b'SOURCE' and
             not block.fields.get(b'TAKE'), 'Copy only plain single-take MIDI or WAV items')
        source = block.children[0]
        need(doc.lines[source.start].split()[1:] in ([b'MIDI'],[b'WAVE']),
             'Copy only embedded MIDI or WAV')
        for node in (block,source):
            for key in (b'IGUID',b'GUID',b'POOLEDEVTS'):
                for i in node.fields.get(key,[]):
                    put(i,key+b' '+guid())
        for field in (b'IID',b'GROUP',b'SEL'):
            for i in block.fields.get(field,[]):
                put(i,b'')
        if not block.fields.get(b'IGUID'):
            lines.insert(1, doc.pad(block.start)+b'  IGUID '+guid()+doc.nl)
    return b''.join(lines)


def clips(doc,q):
    edits = q.get('edits')
    need(type(edits)==list and 1<=len(edits)<=2048,'Provide 1 to 2048 clip edits')
    added = {key:[] for key in doc.track_ids}
    removed = set()
    moved = {}
    used = {}
    size = 0
    for e in edits:
        need(type(e)==dict,'Expected clip edit')
        action = e.get('action')
        if action=='add':
            need(set(e)=={'action','track','item'} and type(e['item'])==dict,'Use track and item')
            target,part = e['track'],e['item']
        else:
            rid = e.get('clip_id')
            row = doc.idx.rows.get(rid) if isinstance(rid,str) else None
            need(row and row.kind=='clip','Select clip_id from project_query')
            need(rid not in used or action==used[rid]=='copy','Conflicting edits to a clip')
            used[rid] = action
            block = doc.blocks[rid]
            if action=='delete':
                need(set(e)=={'action','clip_id'}, 'Delete requires clip_id only')
                removed.add(block)
                continue
            need(action in ('copy','move') and e.keys()<={'action','clip_id','track','position_seconds'},
                 'Expected copy or move, clip_id, position_seconds and optional track')
            target = e.get('track',row.track)
            part = place(doc,block,e.get('position_seconds'),action=='copy')
            size += len(part)
            need(size<=MAX_DOCUMENT,'Excessive item payload')
            if action=='move':
                if target==row.track:
                    moved[block] = part
                    continue
                removed.add(block)
        need(isinstance(target,str) and target in added,'Select a target track-N')
        added[target].append(part)
    patches = [(b.start,b.end+1,b'') for b in removed]
    patches += [(b.start,b.end+1,data) for b,data in moved.items()]
    expected = {}
    for key,t in doc.track_ids.items():
        parts = added[key]
        items = [s for s in parts if isinstance(s,dict)]
        created = []
        if items:
            new = new_material(doc,[dict(name='Item',items=items)])
            created = [chunk(new,b).replace(b'\n',doc.nl) for b in new.track_ids['track-1'].find(b'ITEM')]
        stream = iter(created)
        extra = [next(stream) if isinstance(s,dict) else s for s in parts]
        if extra:
            patches.append((t.end,t.end,b''.join(extra)))
        expected[key] = [moved.get(b) or chunk(doc,b) for b in t.find(b'ITEM') if b not in removed]+extra
    raw = doc.patch(patches)
    saved = Document(raw)
    for key,t in saved.track_ids.items():
        need([chunk(saved,b) for b in t.find(b'ITEM')]==expected[key],'Item readback mismatch')
    return raw, dict(edited_clips=len(edits))


ACTIONS = {'reaper.tracks': (tracks,{'action','tracks'}), 'reaper.clips': (clips,{'edits'}),
           'reaper.markers': (markers,{'edits'})}


def execute(q):
    operation,keys = ACTIONS[q['op']]
    need(q.keys()<=keys|{'op','source','source_sha256','destination'}, 'Unknown arrangement field')
    source = local_rpp(q.get('source'))
    dest = destination(q.get('destination'))
    need(source.parent==dest.parent,'Save the new RPP beside its source to preserve relative media')
    original = read_project(source)
    signature = sha(original)
    need(signature==q.get('source_sha256'),'Source changed. Read the saved RPP again.')
    data,report = operation(Document(original),q)
    return dict(source_sha256=signature, result=dict(**publish(dest,data,source,signature),
                **report, verified=True, requery_ids=True))
