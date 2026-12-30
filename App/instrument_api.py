"""Discover host parameters from the actual instrument state, scoped to one saved instance."""
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from native_events import Arrangement, need
from native_create import _DeviceFields
from plugin_state import cid, make_preset, parse_preset


def digest(data):
    return hashlib.sha256(data).hexdigest()


def native_instances(a):
    for index, row in enumerate(a.track_rows()):
        if row[0] != 'MInstrumentTrackEvent':
            continue
        _, name, _, end = a.archive.node(row[2], row[3])
        token = 'track-' + str(index)
        try:
            _, device = a.attributes(end, row[3], True)
            kind, start, stop, _ = a.archive.obj(device, row[3])
            need(kind == 'MInstrumentTrack', 'Unknown instrument track layout')
            fields = _DeviceFields(a.view, start, stop)
            fields.locations, fields.strings = {}, []
            need(fields.num(2) == 1 and fields.text()[0] == 'VST Multitrack' and fields.num(4) == 8,
                 'Unrecognized instrument header')
            fields.num(4)
            root = ET.Element('device')
            fields.fields(root)
            plugin = root.find("./member[@name='Synth Slot']/member[@name='Plugin']")
            need(plugin is not None, 'No saved VST3 instrument in this slot')
            def field(xpath):
                item = plugin.find(xpath)
                return item.get('value', '') if item is not None else ''
            ident = cid(field("member[@name='Plugin UID']/string[@name='GUID']"))
            blobs = {}
            for key, tag in ((b'Comp','audioComponent'), (b'Cont','editController')):
                element = plugin.find("bin[@name='" + tag + "']")
                if element is not None:
                    pos = fields.locations[element]
                    length = a.archive.uint(pos-4, 4, stop)
                    need(pos+length <= stop, 'Invalid saved plugin state size')
                    blobs[key] = (pos, length)
            need(b'Comp' in blobs, 'Missing component state')
            info = dict(track_id=token, track=name, cid=ident,
                        plugin=field("string[@name='Original Plugin Name']") or field("string[@name='Plugin Name']"),
                        slot_name=field("string[@name='Plugin Name']"), instance=field("string[@name='IDString']"))
        except (ValueError, KeyError, UnicodeError, RuntimeError) as exc:
            yield dict(track_id=token, track=name, unavailable=str(exc)), {}
        else:
            yield info, blobs


def source_state(path, track_id=None, inventory=False):
    if path.suffix.lower() == '.vstpreset':
        state = path.read_bytes()
        ident, _ = parse_preset(state)
        info = dict(track_id='preset', cid=ident, slot_name=path.stem)
        need(track_id in (None, 'preset'), 'Invalid track_id for a preset')
        return digest(state), [info] if inventory else (info,state)
    need(path.suffix.lower() in ('.cpr','.npr'), 'Expected .cpr, .npr or .vstpreset')
    with Arrangement(path) as a:
        sha = digest(a.mapping)
        if inventory:
            return sha, [info for info,_ in native_instances(a)]
        for info, spans in native_instances(a):
            if info['track_id'] == track_id:
                need(not info.get('unavailable'), info.get('unavailable','Unavailable instrument'))
                chunks = {key: bytes(a.view[pos:pos+n]) for key,(pos,n) in spans.items()}
                return sha, (info,make_preset(info['cid'], chunks))
    raise ValueError('Select track_id from instrument.list for this saved project')


def resolve_module(identity, explicit):
    if explicit:
        path = Path(explicit).resolve(strict=True)
        need(path.suffix.lower()=='.vst3','Expected an installed .vst3 module')
        return path
    profile = (Path.home()/'Library/Preferences' if sys.platform == 'darwin'
               else Path(os.environ['APPDATA'])/'Steinberg')
    matches = set()
    for cache in profile.glob('*/*VST3 Cache/vst3plugins.xml'):
        try:
            root = ET.parse(cache).getroot()
        except (ET.ParseError,OSError):
            continue
        for item in root.findall('plugin'):
            if not any(c.findtext('cid','').upper()==identity for c in item.findall('class')):
                continue
            path = Path(item.findtext('path',''))
            if path.exists() and path.suffix.lower()=='.vst3':
                bundle = next((p for p in path.parents if p.suffix.lower()=='.vst3'),path)
                matches.add(bundle.resolve())
    if not matches:
        from instrument_catalog import inventory
        matches={Path(r['plugin_path']) for r in inventory(include_effects=True) if r['cid']==identity}
    if len(matches)!=1:
        raise ValueError('Choose the installed plugin_path for this CID. Found: '+str(sorted(map(str,matches))))
    return matches.pop()


def run_host(folder, module, state, edits=(), *, identity=None, snapshot=False, programs=False):
    name = 'QQDaddyInstrument.exe' if os.name == 'nt' else 'QQDaddyInstrument'
    binary = Path(getattr(sys, '_MEIPASS', Path(__file__).parent)) / 'instrument_host' / name
    if not getattr(sys, 'frozen', False) and os.environ.get('QQ_DADDY_INSTRUMENT_HOST'):
        binary = Path(os.environ['QQ_DADDY_INSTRUMENT_HOST'])
    if not binary.is_file():
        raise ValueError('VST3 parameter host is not installed for this platform')
    folder.mkdir()
    if state is None:
        identity=cid(identity)
        (folder/'default').touch()
    else:
        identity=parse_preset(state)[0]
        (folder/'input.vstpreset').write_bytes(state)
    if snapshot:(folder/'snapshot').touch()
    if programs:(folder/'programs').touch()
    (folder/'changes.txt').write_text(''.join(f'{pid} {v:.17g}\n' for pid,v in edits), encoding='ascii')
    process = subprocess.run([str(binary),str(folder),str(module),identity],
                             stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=180,
                             creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if process.returncode:
        error = folder/'error.txt'
        raise ValueError(error.read_text(encoding='utf8',errors='replace') if error.exists()
                         else f'Isolated plugin process failed ({process.returncode})')
    data=json.loads((folder/'result.json').read_bytes())
    need(data['cid']==identity,'Plugin identity mismatch')
    for row in data['rows']:
        row.update(writable=not (row['read_only'] or row['hidden']),normalized_range=[0,1],
                   step=1/row['steps'] if row['steps']>0 else None,identifier_type='VST3_ParamID')
    return data


def write_exclusive(destination, producer):
    need(destination.parent.is_dir() and not destination.exists(), 'Choose a new file in an existing directory')
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent,suffix=destination.suffix,delete=False) as f:
            tmp = Path(f.name)
        producer(tmp)
        if os.name=='nt':
            os.rename(tmp,destination)
        else:
            os.link(tmp,destination)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def write_result(source, dest, track, original_hash, state):
    identity, chunks = parse_preset(state)
    def produce(tmp):
        if dest.suffix.lower()=='.vstpreset':
            tmp.write_bytes(state)
            need(tmp.read_bytes()==state,'Preset write verification failed')
            return
        need(dest.suffix.lower()==source.suffix.lower() and source.suffix.lower() in ('.cpr','.npr'),
             'Use the same native project format or export a .vstpreset')
        from native_archive_graph import ArchiveGraph
        from native_arrange import fix_relative_audio_paths
        with Arrangement(source) as a:
            need(digest(a.mapping)==original_hash,'Source changed since discovery')
            graph=ArchiveGraph(a)
            spans=next(s for i,s in native_instances(a) if i['track_id']==track)
            need(all(k in spans or not b for k,b in chunks.items() if k in (b'Comp',b'Cont')),
                 'Saved instrument lacks a required state field')
            for key,(pos,n) in spans.items():
                data=chunks.get(key,b'')
                graph.replace_range(pos-4,pos+n,[len(data).to_bytes(4,'big')+data])
            if dest.parent!=source.parent:
                fix_relative_audio_paths(a,graph,dest,bytes(a.view))
            with tmp.open('wb') as f:
                a.write_arrangement(f,graph.render())
        with Arrangement(tmp) as a:
            from native_processing import verify_saved
            verify_saved(graph, ArchiveGraph(a))
        _, (info, reloaded) = source_state(tmp,track)
        actual_id, actual = parse_preset(reloaded)
        need(actual_id==identity and all(actual.get(k,b'')==chunks.get(k,b'') for k in (b'Comp',b'Cont')),
             'Saved native instrument state failed verification')
    write_exclusive(dest,produce)


def execute(q):
    op=q['op']
    if op in ('instrument.discover','instrument.probe','instrument.presets','instrument.load','instrument.audition'):
        from mcp_instruments import invoke
        return invoke(op.replace('.','_'),{k:v for k,v in q.items() if k!='op'},False)
    if op=='instrument.help':
        return dict(schema=1, transport='saved_file', units='normalized 0..1',
                    operations={'instrument.discover':['optional: source, query, exact, vendor, plugin, cid, offset, limit'],
                                'instrument.probe':['cid'],
                                'instrument.presets':['optional: query, exact, vendor, plugin, cid, role (instrument, effect, all), library, category, directory, programs, origin, offset, limit'],
                                'instrument.load':['preset_id','destination','optional for project: target, target_track_id, target_sha256'],
                                'instrument.audition':['source','source_sha256','track_id','cid','seconds','notes:[{pitch,velocity,start,duration,channel?}] and optional cc:[{time,controller,value,channel?}] plus bpm OR from_track:true and optional track_start on saved CPR/NPR','optional: changes, preroll, destination WAV. Use one call for the whole phrase.'],
                                'instrument.list':['source'],
                                'instrument.parameters':['source','track_id','optional: name, exact, id, offset, limit, all, plugin_path'],
                                'instrument.set':['source','track_id','source_sha256','cid','changes:[{id,name,unit,before,value}]','destination','optional: plugin_path']},
                    source_formats=['cpr','npr','vstpreset'],write_formats=['same native project','vstpreset'],
                    cubase_12=dict(profile='cubase_mapped',scope='selected instrument mapped values only',
                                   read='instrument.live.parameters',write='instrument.live.set',
                                   limits='No DirectAccess, preset identity or disk confirmation. Read a new page before each change.'),
                    live_operations=['instrument.live.discover','instrument.live.load_program','instrument.live.ports','instrument.live.configure','instrument.live.status','instrument.live.login','instrument.live.parameters','instrument.live.set'],
                    guidance='Discover again after a track, preset or plugin change. Hidden panel widgets may have no VST3 ParamID.')
    need(op in ('instrument.list','instrument.parameters','instrument.set'),'Unknown instrument operation')
    source=Path(q['source']).resolve(strict=True)
    if op=='instrument.list':
        sha, rows=source_state(source,inventory=True)
        return dict(source_sha256=sha,instances=rows)
    sha,(instance,state)=source_state(source,q.get('track_id'))
    if op == 'instrument.set':
        need(q.get('source_sha256')==sha and q.get('cid')==instance['cid'],'Source or instrument changed; discover again')
    module=resolve_module(instance['cid'],q.get('plugin_path'))
    base=dict(scope='saved_file',source_sha256=sha,instance=instance,module=str(module))
    with tempfile.TemporaryDirectory(prefix='qq-instrument-') as t:
        folder=Path(t)
        data=run_host(folder/'read',module,state)
        rows=data['rows']
        if op=='instrument.parameters':
            if not q.get('all',False):
                rows=[r for r in rows if r['automatable'] and not r['hidden']
                      and not (r['name'].startswith('#') and r['name'][1:].strip().isdigit())]
            needle=q.get('name','').casefold()
            rows=[r for r in rows if needle in r['name'].casefold()]
            if q.get('exact'):rows=[r for r in rows if r['name'].casefold()==needle]
            if 'id' in q:rows=[r for r in rows if r['id']==q['id']]
            start=q.get('offset',0)
            size=q.get('limit',50)
            need(type(start) is int and start>=0 and type(size) is int and 1<=size<=500,'Invalid page')
            return dict(**base,plugin=data['plugin'],total=len(rows),parameters=rows[start:start+size],
                        next_offset=start+size if start+size<len(rows) else None)
        need(not Path(q['destination']).is_symlink(),'Do not write through a symbolic link')
        dest=Path(q['destination']).resolve()
        need(not dest.exists() and dest.parent.is_dir(),'Choose a new destination')
        params={r['id']:r for r in rows}
        changes=q.get('changes')
        need(isinstance(changes,list) and 1<=len(changes)<=512,'Expected 1..512 parameter changes')
        edits={}
        for c in changes:
            pid=c.get('id')
            val=c.get('value')
            need(type(pid) is int and pid in params and pid not in edits,'Unknown or repeated VST3 ParamID')
            need(not params[pid]['read_only'] and not params[pid]['hidden'],'Hidden or read-only parameter')
            need(type(val) in (float,int) and math.isfinite(val) and 0<=val<=1,'Expected normalized value in 0..1')
            need(not params[pid].get('program_change'),'Use instrument.load for programs')
            if 'name' in c:need(c['name']==params[pid]['name'],'Parameter name changed')
            if 'unit' in c:need(c['unit']==params[pid]['unit'],'Parameter units changed')
            if 'before' in c:need(type(c['before']) in (float,int) and abs(c['before']-params[pid]['value'])<1e-6,'Parameter value changed')
            edits[pid]=val
        run_host(folder/'edit',module,state,edits.items())
        changed=(folder/'edit'/'edited.vstpreset').read_bytes()
        _,old_chunks=parse_preset(state)
        new_id,new_chunks=parse_preset(changed)
        old_chunks.update({k:v for k,v in new_chunks.items() if k in (b'Comp',b'Cont')})
        changed=make_preset(new_id,old_chunks)
        fresh=run_host(folder/'reopen',module,changed)
        after={r['id']:r for r in fresh['rows']}
        receipt=[]
        for pid,value in edits.items():
            actual=after[pid]
            expected=round(value*actual['steps'])/actual['steps'] if actual['steps']>0 else value
            need(actual['name']==params[pid]['name'] and actual['unit']==params[pid]['unit'] and abs(actual['value']-expected)<1e-4,
                 f'Parameter {pid} did not retain the requested value after reload')
            receipt.append(dict(id=pid,name=actual['name'],before=params[pid]['value'],requested=value,readback=actual['value'],display=actual['display'],unit=actual['unit']))
        need(digest(source.read_bytes())==sha,'Source changed during edit')
        write_result(source,dest,instance['track_id'],sha,changed)
        return dict(**base,destination=str(dest),destination_sha256=digest(dest.read_bytes()),verified=True,changes=receipt)

