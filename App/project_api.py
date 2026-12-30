"""Local, paged project inspection and hash-bound edits to an exclusive new file."""
import bisect
from collections import Counter, defaultdict
import hashlib
import json
import math
import os
from pathlib import Path
import sys

from convert_project import VERSION
from parameter_model import number


def index(path):
    suffix=path.suffix.lower()
    if suffix in ('.cpr','.npr'):
        from parameter_native import read
    elif suffix in ('.mid','.midi'):
        from parameter_midi import read
    else:raise ValueError('Expected CPR, NPR, MID or MIDI. Use the conversion command for ACEP or XML.')
    return read(path)


def matches(row,q,ppq):
    if q.get('track') and q['track'].casefold() not in (row.track.casefold(),row.id.split('/')[0].casefold()):return False
    if q.get('lane') and str(q['lane']).casefold() not in ' '.join(str(row.values.get(k,'')) for k in ('lane_id','tag','target','name')).casefold():return False
    if q.get('id') and row.id!=q['id']:return False
    if q.get('kind') and q['kind']!=row.kind:return False
    beat=None if row.tick is None else (row.tick-q.get('first_beat_tick',0))/ppq
    for field,value in [('beat',beat),('seconds',row.second),('tick',row.tick)]:
        lo,hi=q.get('from_'+field),q.get('to_'+field)
        if lo is not None and (value is None or value<lo):return False
        if hi is not None and (value is None or value>=hi):return False
    return True


def map_articulations(idx, rules):
    if not isinstance(rules,list) or len(rules)>128:raise ValueError('Expected up to 128 articulation rules')
    lookup={}
    for rule in rules:
        keys={'track_id','channel','pitch','name'}
        if set(rule)!=keys or rule['track_id'] not in idx.rows or idx.rows[rule['track_id']].kind!='track':
            raise ValueError('An articulation rule needs a known track_id, channel, pitch and name')
        if not isinstance(rule['name'],str) or not 0<len(rule['name'])<=80:raise ValueError('Invalid articulation name')
        key=(rule['track_id'],number(rule['channel'],1,16,True),number(rule['pitch'],0,127,True))
        if key in lookup:raise ValueError('Duplicate keyswitch rule')
        lookup[key]=rule['name']
    active={}
    for row in sorted((r for r in idx.rows.values() if r.kind=='note'),key=lambda r:r.tick):
        scope=(row.id.split('/')[0],row.values['channel'])
        key=scope+(row.values['pitch'],)
        if key in lookup:
            active[scope]=lookup[key]
            row.values['keyswitch']=True
        if scope in active:row.values['mapped_articulation']=active[scope]


def records(idx,q):
    term=q.get('parameter','').casefold()
    for r in idx.rows.values():
        if not matches(r,q,idx.ppq):continue
        item=dict(id=r.id,track=r.track,kind=r.kind)
        if r.tick is not None:item.update(tick=r.tick,beat=(r.tick-q.get('first_beat_tick',0))/idx.ppq)
        if r.second is not None:item['seconds']=r.second
        if term:
            for key,v in r.values.items():
                if term in key.casefold():
                    if isinstance(v,str) and len(v)>512:v={'preview':v[:512],'length':len(v)}
                    yield dict(item,parameter=key,value=v,writable=key in r.setters)
        else:
            vals=r.values if r.kind!='channel' else {k:r.values[k] for k in ('device_flags','fader_db','pan') if k in r.values}
            if r.kind == 'audio' and hasattr(idx,'audio_positions'):
                item['timebase'] = ('musical' if 'start_tick' in vals else
                                    'linear' if 'start_seconds' in vals else 'unknown')
                if r.id in idx.audio_positions:
                    key, _, _, lo, hi, prev, nxt, extent = idx.audio_positions[r.id]
                    item['position_limits'] = dict(parameter=key, minimum=lo, maximum=hi,
                                                   previous_id=prev, next_id=nxt, track_end=extent,
                                                   scope='single_edit_preserve_final_order')
            if hasattr(r,'marker_limits'):item['position_limits']=r.marker_limits
            if r.kind=='clip' and hasattr(idx,'song_parts') and r.values.get('native_type')=='MusicPart':
                item['song_edit']=dict(can_apply=r.id in idx.song_parts,
                    can_replace=idx.song_parts.get(r.id,(None,False))[1],reason=idx.song_blocked.get(r.id))
            yield dict(item,values=vals,writable=sorted(r.setters))


def page(items,q):
    offset=number(q.get('offset',0),0,10**9,True)
    limit=number(q.get('limit',25),1,100,True)
    import itertools
    rows=list(itertools.islice(items,offset,offset+limit+1))
    return dict(items=rows[:limit],next_offset=offset+limit if len(rows)>limit else None)


def review(idx,q):
    notes=[r for r in idx.rows.values() if r.kind=='note' and matches(r,q,idx.ppq)]
    anchor=number(q.get('first_beat_tick',0),-1e12,1e12)
    if 'reference' not in q:
        div=q.get('grid',16)
        if div not in (4,8,16):raise ValueError('grid must be 4, 8 or 16')
        step=idx.ppq*4/div
        for r in notes:
            proposed=anchor+round((r.tick-anchor)/step)*step
            if abs(proposed-r.tick)>q.get('tolerance_ticks',0):
                yield dict(reason='grid_deviation',id=r.id,track=r.track,tick=r.tick,
                           pitch=r.values['pitch'],proposed_tick=proposed,delta_ticks=proposed-r.tick)
        return
    if not q.get('track') or not q.get('reference_track'):
        raise ValueError('Identify both track and reference_track when comparing parts')
    ref=index(Path(q['reference']))
    target_ids={r.id.split('/')[0] for r in idx.rows.values() if r.kind=='track' and matches(r,{'track':q['track']},idx.ppq)}
    ref_ids={r.id for r in ref.rows.values() if r.kind=='track' and matches(r,{'track':q['reference_track']},ref.ppq)}
    if len(target_ids)!=1 or len(ref_ids)!=1:raise ValueError('Use unique track IDs for comparison')
    by_pitch=defaultdict(list)
    other=defaultdict(list)
    for r in idx.rows.values():
        if r.kind=='note':
            dest=by_pitch if r.id.split('/')[0] in target_ids else other
            dest[r.values['pitch']].append((r.tick,r.id))
    for d in [by_pitch,other]:
        for v in d.values():v.sort()
    tolerance=number(q.get('tolerance_ticks',idx.ppq/32),0,idx.ppq)
    def nearby(d,p,t):
        seq=d.get(p,[])
        start=bisect.bisect_left(seq,(t-tolerance,''))
        return next((i for tt,i in seq[start:start+1] if tt<=t+tolerance),None)
    for r in ref.rows.values():
        if r.kind!='note' or r.id.split('/')[0] not in ref_ids:continue
        t=anchor+(r.tick-q.get('reference_first_beat_tick',0))*idx.ppq/ref.ppq
        from parameter_model import Row
        probe=Row('',q['track'],'note',{},t)
        if idx.clock:
            clock_ticks=[point[2] for point in idx.clock]
            period,sec,t0,_=idx.clock[max(0,bisect.bisect_right(clock_ticks,t)-1)]
            probe.second=sec+(t-t0)*period/idx.ppq
        if not matches(probe,q,idx.ppq):continue
        pitch=r.values['pitch']
        if nearby(by_pitch,pitch,t):continue
        octave=nearby(by_pitch,pitch-12,t) or nearby(by_pitch,pitch+12,t)
        alternate=nearby(other,pitch,t)
        yield dict(expected_seconds=probe.second,reason='possible_octave' if octave else 'possible_track_bleed' if alternate else 'missing_from_target',
                   track=q['track'],expected_tick=t,expected_pitch=pitch,reference_id=r.id,
                   candidate_id=octave or alternate,requires_confirmation=True)


def audio_moves(idx, requested, collect):
    """Constrain the final order, independent of the order of edits in a request."""
    from parameter_model import scalar
    positions = getattr(idx, 'audio_positions', {})
    for rid, changes in requested.items():
        if rid not in positions:
            continue
        key, address, scale, low, high, prev, nxt, extent = positions[rid]
        if key not in changes:
            continue
        lo = requested.get(prev, {}).get(key, low)
        hi = requested.get(nxt, {}).get(key, high)
        row = idx.rows[rid]
        try:
            lo = number(lo, 0, extent)
            hi = number(hi, 0, extent)
            for patch in scalar(address, '>d', lo, hi, lambda v: v/scale)(changes[key]):
                collect(patch)
        except (ValueError, OverflowError) as exc:
            raise ValueError(f'{rid} ({row.track}) {key}={changes[key]!r} outside [{lo}, {hi}]. '
                             f'Adjacent events: {prev}, {nxt}. Keep final order and track extent. '
                             'For tempo alignment use set_tempo_map with preserve_audio_absolute_seconds=true.') from exc


def apply_copy(source,idx,q):
    if q.get('source_sha256')!=idx.sha:raise ValueError('Source fingerprint changed or missing')
    destination=Path(q['destination']).absolute()
    if destination.suffix.lower()!=source.suffix.lower() or destination.exists():
        raise ValueError('Choose a new file with the same extension')
    source_data=source.read_bytes()
    if hashlib.sha256(source_data).hexdigest()!=idx.sha:raise ValueError('Source changed during inspection')
    changes=q.get('changes')
    if type(changes)!=list or not 1<=len(changes)<=2048:raise ValueError('Expected 1–2048 confirmed changes')
    requested=defaultdict(dict)
    patches={}
    def collect(edit):
        start,sz,data=(edit[0],len(edit[1]),edit[1]) if len(edit)==2 else edit
        if start<0 or start+sz>len(source_data):raise ValueError('Edit outside file')
        existing=patches.get(start)
        if existing is not None and existing!=(sz,data):raise ValueError('Conflicting updates to shared field')
        patches[start]=(sz,data)
    for edit in changes:
        rid,key=edit['id'],edit['parameter']
        if source.suffix.lower() in ('.cpr','.npr') and key in ('name','track','Name/String') and rid in idx.rows and idx.rows[rid].kind in ('channel','track'):
            raise ValueError('Use track_tree then rename_tracks with changes=[{id,expect,name}] for saved track names. No live connection needed.')
        if rid not in idx.rows and isinstance(rid, str) and rid.startswith(('tempo/', 'meter/')):
            raise ValueError(f'{rid} does not exist. Use set_tempo_map to add or remove native clock events.'
                             if source.suffix.lower() in ('.cpr', '.npr') else f'{rid} does not exist.')
        if rid not in idx.rows:
            raise ValueError('Unknown ID. Repeat query.'+(' Use edit_markers to add a point marker.' if source.suffix.lower() in ('.cpr','.npr') else ''))
        row=idx.rows[rid]
        if not matches(row,q,idx.ppq):raise ValueError('Edit outside requested filter: '+rid)
        if q.get('parameter') and q['parameter'].casefold() not in key.casefold():raise ValueError('Edit outside parameter filter')
        if key not in row.setters or key in requested[rid]:raise ValueError(f'Unsupported or repeated edit {rid}/{key}')
        if row.values[key]!=edit['expect']:raise ValueError(f'Original value changed: {rid}/{key}')
        if key in ('start_tick','start_seconds') and rid in getattr(idx, 'audio_positions', {}):
            if type(edit['value']) not in (int,float) or not math.isfinite(edit['value']):
                raise ValueError(f'{rid} ({row.track}) {key}: expected a finite number')
        else:
            try:
                for patch in row.setters[key](edit['value']):collect(patch)
            except ValueError as exc:
                raise ValueError(f'{rid} ({row.track}) {key}: {exc}') from exc
        requested[rid][key]=edit['value']
    if any(idx.rows[key].kind=='arranger_section' for key in requested):
        from parameter_arranger import validate_edits
        validate_edits(idx,requested)
    audio_moves(idx, requested, collect)
    native=source.suffix.lower() in ('.npr','.cpr')
    if native and any('start_tick' in v and 'end_tick' in v for v in requested.values()):
        raise ValueError('Edit native start and end in separate verified copies')
    buf=bytearray(source_data)
    for start,(sz,data) in patches.items():
        if len(data)!=sz:raise ValueError('Unexpected variable-size field')
        buf[start:start+sz]=data
    for finalize in idx.finalizers:
        for patch in finalize(buf,requested):collect(patch)
    spans=sorted((p,size,data) for p,(size,data) in patches.items() if source_data[p:p+size]!=data)
    prev=0
    destination.parent.mkdir(parents=True,exist_ok=True)
    from project_stage import open_stage
    temp = None
    try:
        with open_stage(destination, '.ace-daw-') as f:
            temp=Path(f.name)
            for start,size,data in spans:
                if start<prev:raise ValueError('Overlapping writes')
                f.write(memoryview(source_data)[prev:start])
                f.write(data)
                prev=start+size
            f.write(memoryview(source_data)[prev:])
        # Independently verify every untouched span from the actual on-disk copy.
        src_at=0
        with temp.open('rb') as check:
            def unchanged(stop):
                nonlocal src_at
                while src_at<stop:
                    size=min(1024*1024,stop-src_at)
                    if check.read(size)!=memoryview(source_data)[src_at:src_at+size]:
                        raise ValueError('Unexpected difference outside requested spans')
                    src_at+=size
            for start,size,data in spans:
                unchanged(start)
                if check.read(len(data))!=data:raise ValueError('Incorrect field bytes on disk')
                src_at+=size
            unchanged(len(source_data))
            if check.read(1):raise ValueError('Unexpected trailing bytes')
        back=index(temp)
        if idx.rows.keys()!=back.rows.keys() or idx.gaps!=back.gaps:raise ValueError('Record inventory changed')
        receipts=[]
        clock_changed=any(idx.rows[rid].kind=='tempo' for rid in requested)
        for rid,r in idx.rows.items():
            changed=requested.get(rid,{})
            new=back.rows[rid]
            if not changed:
                if r.values!=new.values:raise ValueError('Unrequested record changed: '+rid)
                if not clock_changed and (r.tick,r.second)!=(new.tick,new.second):
                    raise ValueError('Unrequested timeline position changed: '+rid)
                if clock_changed and r.tick!=new.tick and r.second!=new.second:
                    raise ValueError('Both beat and seconds moved outside the requested tempo edit: '+rid)
                continue
            allowed=set(changed)
            if 'fader_db' in allowed:allowed.update(('Volume/Value','Volume/AnchorValue'))
            if 'program' in allowed:allowed.add('data1')
            if 'bend' in allowed:allowed.update(('data1','data2'))
            if 'high_resolution' in allowed:allowed.update(('velocity','value'))
            if 'pan' in allowed:allowed.add('Panner/audioComponent')
            if 'source_offset_seconds' in allowed:allowed.add('pool_offset_seconds')
            if allowed.intersection(('velocity','value')):allowed.add('high_resolution')
            if native and 'start_tick' in changed:allowed.add('end_tick')
            unexpected=[k for k in r.values.keys()|new.values.keys() if k not in allowed and r.values.get(k)!=new.values.get(k)]
            if unexpected:raise ValueError(f'Unexpected change {rid}: {unexpected[:8]}; keep the copy near its media')
            if any(k not in new.setters for k in changed):
                raise ValueError(f'Edited field outside supported bounds: {rid}')
            for key,v in changed.items():
                actual=new.values.get(key)
                if isinstance(v,str):ok=actual==v
                elif type(v) is bool:ok=actual is v
                elif key=='bpm' and not native:ok=actual is not None and round(6e7/actual)==round(6e7/v)
                else:ok=actual is not None and math.isclose(actual,v,rel_tol=0 if key.endswith(('tick','ticks','seconds')) else 2e-7,abs_tol=2e-6)
                if not ok:raise ValueError(f'Readback mismatch: {rid}/{key}')
                receipts.append(dict(id=rid,parameter=key,before=r.values[key],after=actual))
        with source.open('rb') as f:
            digest=hashlib.sha256()
            for block in iter(lambda:f.read(1024*1024),b''):digest.update(block)
        if digest.hexdigest()!=idx.sha:raise ValueError('Source changed before publication')
        os.link(temp,destination)
        return dict(write_mode='verified_source_edit',destination=str(destination),source_sha256=idx.sha,
                    output_sha256=back.sha,changes=receipts,span_count=len(spans),
                    checked_records=len(idx.rows),untouched_bytes=len(source_data)-sum(n for _,n,_ in spans))
    finally:
        if temp is not None:temp.unlink(missing_ok=True)


def transfer_project(q):
    from app import transfer

    bool_options = ('bake_fades', 'static_only', 'presets_only')
    fields = {'op', 'source', 'format', 'output_dir', 'reuse_media_map', 'song_template', 'song_template_sha256', 'song_source_sha256','als_template','als_template_sha256','als_source_sha256','logic_stacks','logic_review', *bool_options}
    extra = q.keys() - fields
    if extra:
        raise ValueError('Unknown transfer field: ' + ', '.join(sorted(extra)))
    from migration_in import OUTPUTS
    if q.get('format') not in OUTPUTS:raise ValueError('Expected: '+', '.join(OUTPUTS))
    for field in ('source', 'output_dir', 'reuse_media_map', 'song_template','als_template'):
        if field == 'source' or field in q:
            if not isinstance(q.get(field), str) or not q[field].strip():
                raise ValueError('Expected a path for ' + field)
    for field in bool_options:
        if field in q and type(q[field]) is not bool:
            raise ValueError('Expected a boolean for ' + field)

    if 'logic_review' in q and type(q['logic_review']) is not dict:
        raise ValueError('logic_review requires a source fingerprint and explicit decisions')
    if 'logic_stacks' in q and type(q['logic_stacks']) is not dict:
        raise ValueError('logic_stacks requires a source fingerprint and confirmed ranges')
    source = Path(q['source']).resolve(strict=True)
    report = transfer(source, q.get('output_dir', source.parent), q['format'],
                      log=lambda message: None, bake_fades=q.get('bake_fades', False),
                      static_only=q.get('static_only', True), reuse_file=q.get('reuse_media_map'),
                      load_plugins=not q.get('presets_only', False), song_template=q.get('song_template'),
                      song_template_sha256=q.get('song_template_sha256'), song_source_sha256=q.get('song_source_sha256'),
                      als_template=q.get('als_template'),als_template_sha256=q.get('als_template_sha256'),als_source_sha256=q.get('als_source_sha256'),
                      logic_stacks=q.get('logic_stacks'),logic_review=q.get('logic_review'))
    return dict(version=VERSION, result=report)


def execute(q):
    if type(q)!=dict:raise ValueError('Expected a JSON request object')
    op=q['op']
    from product_edition import current
    if not current.has_stems and isinstance(op,str) and op.startswith(('drums.','stems.')):
        raise ValueError('分轨功能仅在完整版中提供。 Stem separation is available in QQ Daddy Full.')
    if op in ('als.notes','als.markers','als.preview'):
        from live_set import execute as live
        return live(Path(q['source']),q,VERSION)
    if op=='reaper.preview':
        from reaper_preview import preview
        return dict(version=VERSION, **preview(q))
    if op=='reaper.locate':
        from reaper_timeline import locate
        return dict(version=VERSION, **locate(q))
    if op=='reaper.create':
        from reaper_project import create as create_rpp
        return dict(version=VERSION,result=create_rpp(q))
    if op in ('reaper.tracks','reaper.clips','reaper.markers'):
        from reaper_arrange import execute as arrange_rpp
        return dict(version=VERSION,**arrange_rpp(q))
    if op=='reaper.events':
        from reaper_project import execute as edit_rpp
        return edit_rpp(Path(q['source']),q,VERSION)
    if op=='reaper.fx':
        from reaper_fx import execute as reaper_fx
        return dict(version=VERSION,**reaper_fx(q))
    if op=='reaper.render':
        from reaper_render import execute as render_saved_rpp
        return dict(version=VERSION, **render_saved_rpp(q))
    if op in ('mixdown.preflight','mixdown.verify'):
        from mcp_mixdown import offline
        return dict(version=VERSION, **offline(q))
    if isinstance(op, str) and op.startswith('instrument.live.'):
        from instrument_live import execute as live_instrument
        return dict(version=VERSION, **live_instrument(q))
    if isinstance(op, str) and op.startswith('instrument.'):
        from instrument_api import execute as saved_instrument
        return dict(version=VERSION, **saved_instrument(q))
    if op=='ptx.inspect' or (op=='summary' and Path(q.get('source','')).suffix.lower()=='.ptx'):
        from ptx_audio import inspect_request
        return inspect_request(q)
    if op=='fl.create':
        from fl_project import create
        return create(q,VERSION)
    if op=='logic.reference_copy':
        from logic_arrangement import reference_copy
        return dict(version=VERSION,result=reference_copy(q))
    if op=='logic.verify_transfer':
        from logic_target import verify
        import logic_project as lp
        args=dict(q)
        reference=args.pop('reference_only',False)
        lp.need(type(reference) is bool,'Expected boolean reference_only')
        receipt=args.pop('host_receipt',None)
        if 'host_receipt' in q:
            lp.need(type(receipt) is str and receipt,'Expected the original transfer receipt')
        if reference:
            lp.need('source_sha256' in args and 'target_sha256' in args,'核对副本需要源和目标的指纹。')
        from parameter_native import read as native_read
        result=verify(args,lambda p:native_read(p,local_transfer_media=True),records,
                      reference=reference,host_receipt=receipt)
        return dict(version=VERSION,result=result)
    if op in ('logic.create','logic.import','logic.notes') or (
            op in ('query','summary','apply') and isinstance(q.get('source'),str)
            and Path(q['source']).suffix.lower()=='.logicx'):
        from logic_project import execute as logic_execute
        return logic_execute(q,VERSION)
    if op == 'transfer':
        return transfer_project(q)
    if isinstance(op, str) and op.startswith('score.'):
        from score_document import execute as execute_score
        return execute_score(q)
    if isinstance(op, str) and op.startswith('prism.'):
        from prism_api import execute as execute_prism
        return execute_prism(q)
    if op == 'transcribe':
        from transcription import transcribe
        return transcribe(q)

    if op == 'stems.download':
        from msst_assets import ASSETS, prepare
        from stem_location import optional_folder
        key = q['model']
        if key == 'vocal_trio':
            key = 'duality'
        if key not in ASSETS:
            raise ValueError('Only optional MSST models can be downloaded')
        folder = optional_folder(ASSETS[key]['file'])
        prepare(key, folder, None, lambda n: None)
        return dict(version=VERSION, model=key, path=str(folder/ASSETS[key]['file']))
    if op in ('stems.models', 'drums.models'):
        from stem_catalog import DRUM, MODELS
        from stem_help import NOTES
        from msst_assets import ASSETS
        import stem_location
        base = stem_location.root()
        return dict(version=VERSION, stem_resources_dir=str(base), resources_reachable=(base/'Stem Engine/qq_stem_worker.py').is_file(),
                    models=[dict(id=k, category=v.category, name=v.label, stems=v.stems,
                    help_zh=NOTES[k][0], help_en=NOTES[k][1], model_bytes=ASSETS.get('duality' if k=='vocal_trio' else k,{}).get('bytes'))
                    for k,v in MODELS.items() if op == 'stems.models' or v.category == DRUM],
                    devices=['auto','cpu','gpu'],input_formats=['wav','mp3'],output_formats=['auto','wav','mp3'],default_output_format='auto')
    if op in ('drums.split','stems.split'):
        from native_create import keys, path_value
        from stem_io import separate
        keys(q, 'op source model device layout output_parent output_format')
        model = q.get('model', 'mdx5')
        if op == 'drums.split' and model not in ('mdx5', 'mdx6'):
            raise ValueError('Use stems.split for song and vocal models')
        return dict(version=VERSION, result=separate(path_value(q.get('source'), ('.wav','.wave','.mp3')), output_format=q.get('output_format','auto'),
                    model=model, layout=q.get('layout','native'), device=q.get('device','auto'),
                    output_parent=q.get('output_parent')))
    if op == 'drums.attach':
        from drum_project import attach
        return dict(version=VERSION, result=attach(q))

    if op=='native.probe':
        if set(q)!={'op','source'}:
            raise ValueError('native.probe expects only source')
        from native_probe import probe
        return probe(Path(q['source']),VERSION)[1]

    if op=='diagnose_project':
        from project_diagnosis import diagnose
        return dict(version=VERSION,**diagnose(q))
    if op=='midi_parts':
        from native_parts import inventory
        return dict(version=VERSION,**inventory(q))
    if op=='restore_midi_cc' and q.get('action')!='save':
        from native_restore import check
        return dict(version=VERSION, result=check(q))
    if op in ('track_tree', 'arrange_tracks', 'rename_tracks', 'add_cc', 'edit_midi_parts', 'restore_midi_cc', 'edit_markers'):
        from native_arrange import arrange, read_tree
        if op == 'track_tree':
            return dict(version=VERSION, **read_tree(q))
        return dict(version=VERSION, result=arrange(q))

    if op == 'create_project':
        if str(q.get('destination','')).lower().endswith('.flp'):
            from fl_project import create_seconds
            return create_seconds(q,VERSION)
        from native_create import create_from_request
        return dict(version=VERSION, result=create_from_request(q))
    if op == 'analyze_tempo':
        from tempo_analysis import analyze
        return dict(version=VERSION, result=analyze(q))
    if op == 'set_tempo_map':
        from native_clock import write_clock
        return dict(version=VERSION, result=write_clock(q))

    if op=='tempo_midi':
        from tempo_anchors import create
        return dict(version=VERSION,result=create(q))
    if op=='song.replace_notes':
        from native_session_read import execute as edit_song
        return edit_song(Path(q['source']).absolute(),q,VERSION)
    if op not in ('summary','query','gaps','review','apply'):raise ValueError('Unknown operation')
    allowed={'op','source','track','kind','id','lane','parameter','first_beat_tick','offset','limit','from_tick','to_tick',
             'from_beat','to_beat','from_seconds','to_seconds','destination','source_sha256','changes',
             'reference','reference_track','reference_first_beat_tick','grid','tolerance_ticks','articulations'}
    extra=q.keys()-allowed
    if extra:raise ValueError('Unknown request field: '+', '.join(sorted(extra)))
    path=Path(q['source']).absolute()
    from native_session_read import FORMATS as native_sessions, execute as inspect_session
    if path.suffix.lower() in native_sessions:
        return inspect_session(path,q,VERSION)
    from portable_projects import FORMATS, execute as edit_portable
    if path.suffix.lower() in FORMATS:
        return edit_portable(path,q,VERSION)
    if op == 'query' and path.suffix.lower() in ('.cpr','.npr') and q.get('kind'):
        kinds = ('track','channel','audio','tempo','meter','note','cc','pitch_bend','program','aftertouch',
                 'poly_pressure','automation','automation_lane','chord','scale','marker','video',
                 'arranger_section','arranger_chain','pattern')
        if q['kind'] not in kinds:
            raise ValueError(f"Unknown CPR/NPR kind {q['kind']!r}. For audio events use kind=audio. "
                             "Use summary.counts and follow next_offset. Available kinds: "+', '.join(kinds))
    idx=index(path)
    if 'articulations' in q:
        if op!='query':raise ValueError('Articulation maps apply to queries')
        map_articulations(idx,q['articulations'])
    base=dict(version=VERSION,source_sha256=idx.sha,ppq=idx.ppq,gap_count=len(idx.gaps))
    if op=='summary':
        summary=dict(base,counts=dict(Counter(r.kind for r in idx.rows.values())))
        text_warnings=[r.id for r in idx.rows.values() if r.kind=='channel' and '_text_encoding_warning' in r.values]
        if summary['counts'].get('pattern'):
            summary['pattern_steps_decoded']=False
            summary['pattern_hint']='Query kind=pattern for positions. Convert Pattern to MIDI Part in a copy before a full note transfer.'
        if text_warnings:summary['escaped_channel_text']=text_warnings
        return summary
    if op=='apply':return dict(base,**{'result':apply_copy(path,idx,q)})
    if op=='query':items=records(idx,q)
    elif op=='gaps':items=iter(idx.gaps)
    else:items=review(idx,q)
    return dict(base,**page(items,q))


def main(argv):
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('request',help='JSON file or - for UTF-8 stdin')
    parser.add_argument('--result-file',help='new UTF-8 JSON receipt')
    args=parser.parse_args(argv)
    result_path=Path(args.result_file) if args.result_file else None
    if result_path and (result_path.suffix.lower()!='.json' or result_path.exists()):
        if sys.stderr is not None:print('Choose a new .json result file',file=sys.stderr)
        return 1
    out=result_path.open('x',encoding='utf8') if result_path else None
    try:
        data=sys.stdin.buffer.read() if args.request=='-' else Path(args.request).read_bytes()
        result=execute(json.loads(data.decode('utf-8-sig')))
        code=0
    except Exception as ex:
        result={'error':str(ex),'type':type(ex).__name__}
        code=1
    raw=json.dumps(result,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    if out:
        with out:out.write(raw+'\n')
    if sys.stdout is not None:
        sys.stdout.buffer.write((raw+'\n').encode('utf8'))
    return code
