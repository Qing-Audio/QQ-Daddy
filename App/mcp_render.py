"""Per-stdio-session independent renders. Never start the transport, DAW or audio device."""
import json
import math
import secrets
import sys
import threading
import time
from contextlib import redirect_stdout

from mcp_projects import PATH, TEXT, tool
import offline_audio as oa
from native_events import need

RATE=48000
MAX_CLIPS=4
TTL=180
_store={}
_lock=threading.RLock()


def number(lo,hi,kind='number'):
    return dict(type=kind,minimum=lo,maximum=hi)


def obj(properties,required):
    return dict(type='object',properties=properties,required=required,additionalProperties=False)


def sequence(spec,n):
    return dict(type='array',items=spec,maxItems=n)


PAGE=dict(offset=number(0,1000000,'integer'),limit=number(1,100,'integer'))
CID=dict(type='string',pattern='^[A-Fa-f0-9]{32}$')
SLOT=number(-1,103,'integer')
SOURCE=dict(source=PATH,source_sha256=dict(type='string',pattern='^[a-fA-F0-9]{64}$'),track_id=TEXT)
OPTIONS=dict(**SOURCE,chain=dict(type='string',enum=['dry','saved'],default='dry'),
             effects=sequence(obj(dict(cid=CID,preset=PATH),['cid']),4))
EDIT=dict(slot=SLOT,cid=CID,id=number(0,4294967295,'integer'),name=TEXT,value=number(0,1))
HANDLE=dict(type='string',minLength=32,maxLength=32)

POST=obj(dict(pan_law=dict(type='string',enum=['equal_power']),
              layout=dict(type='string',enum=['mono','stereo_balance']),
              pan=number(-10,10),fader_db=number(-160,24)),['pan_law'])
TOOLS={t['name']:t for t in [
    tool('render_sources','Start here for silent independent rendering. List tracks and SHA256 of a local saved '
         'CPR/NPR or WAV/AIFF/FLAC. Does not access the running DAW.',dict(source=PATH,**PAGE),['source']),
    tool('render_chain','Inspect saved track and preview chain without launching plugins. Default dry includes '
         'the instrument. Set chain=saved to include supported enabled inserts. effects adds local VST3s by CID.',
         OPTIONS,list(SOURCE)),
    tool('render_parameters','Load one trusted local VST3 in a separate process. Get its native parameter IDs, '
         'names and normalized values. Use the same chain and effects as render_chain. No live writes.',
         dict(**OPTIONS,slot=SLOT,query=TEXT,**PAGE),[*SOURCE,'slot']),
    tool('render_segment','Independent preview in RAM at 48 kHz stereo. Never a native mixdown. Cubase edits, sends and master bus are not verified. '
         'Times in seconds. Use trusted files/plugins only. No host playback. Optional normalized changes apply '
         'to this preview only. Default pre-fader. For saved CPR/NPR audio, post_fader with explicit pan_law '
         'equal_power models static mono panning or stereo balance. No automation, routing or mix bus. '
         'Additional sum_tracks use their own saved pan and fader. levels=true adds stereo RMS, peaks and '
         'gated loudness. Optional preview_layout reopens symmetric inserts with a different bus width for '
         'mono media only. Input trim applies before effects to each previewed track. Release within 180 seconds.',
         dict(**OPTIONS,start=number(0,864000),seconds=number(.05,30),preroll=number(0,10),
              preview_layout=dict(type='string',enum=['mono','stereo_balance']),post_fader=POST,levels=dict(type='boolean'),sum_tracks=sequence(TEXT,7),input_trim_db=number(-90,24),
              changes=sequence(obj(EDIT,list(EDIT)),128)),[*SOURCE,'start','seconds'],True),
    tool('render_display','For shared Qing Audio curves use plugin_history_list first. Windows and macOS. Request native editor PNGs of one trusted offline VST3 insert '
         'and the sound from that same in-memory render. Use render_chain first. No access to any live DAW. '
         'Times relative to the requested audio. Optional region in client pixels. Stale or blank displays '
         'are not measurements. Retry audio via render_segment if needed. Release the audio handle.',
         dict(**OPTIONS,start=number(0,864000),seconds=number(.1,8),preroll=number(0,2),
              changes=sequence(obj(EDIT,list(EDIT)),128),
              slot=number(0,103,'integer'),cid=CID,at=number(0,8),stop_ms=number(0,2000,'integer'),
              phases=sequence(dict(type='string',enum=['before','during','end','stopped']),4),
              region=obj(dict(x=number(0,3839,'integer'),y=number(0,2159,'integer'),
                              width=number(8,3840,'integer'),height=number(8,2160,'integer')),
                         ['x','y','width','height'])),
         [*SOURCE,'slot','cid','start','seconds'],True),
    tool('listen_render','Return up to 4 seconds from a RAM handle as PCM16 WAV, offset in seconds. '
         'Pass the other aligned handle as match_to on BOTH listens for level matching. Only attenuates '
         'the playback copy. release=true discards this clip after encoding. No sound device.',
         dict(handle=HANDLE,match_to=HANDLE,offset=number(0,22369),seconds=number(.05,4),
              release=dict(type='boolean')),['handle'],True),
    tool('compare_renders','Compare aligned RAM previews of the same source, track, start and length. '
         'Returns before, after, level deltas and difference signal metrics.',
         dict(before=HANDLE,after=HANDLE),['before','after']),
    tool('render_status','Check RAM usage and time remaining for this session. No host access.',{},[]),
    tool('release_render','Wipe and release one preview in this session immediately.',dict(handle=HANDLE),['handle'],True)
]}


def validate(arg,schema):
    import re
    kind=schema['type']
    if kind=='object':
        need(type(arg) is dict and set(schema['required'])<=arg.keys()<=schema['properties'].keys(),
             'Unexpected or missing arguments. Check the tool schema.')
        for k,v in arg.items():validate(v,schema['properties'][k])
    elif kind=='array':
        need(type(arg) is list and len(arg)<=schema['maxItems'],'Invalid array length')
        for v in arg:validate(v,schema['items'])
    elif kind=='boolean':
        need(type(arg) is bool,'Expected a boolean')
    elif kind=='string':
        need(type(arg) is str and schema.get('minLength',1)<=len(arg)<=schema.get('maxLength',4096)
             and ('pattern' not in schema or re.fullmatch(schema['pattern'],arg))
             and ('enum' not in schema or arg in schema['enum']),'Invalid text, identifier or option')
    else:
        need(type(arg) in ((int,) if kind=='integer' else (int,float)) and
             schema['minimum']<=arg<=schema['maximum'],'Number outside permitted range')


def metrics(buf,reference=None):
    """Bound scratch space even when A/B covers a long continuous phrase."""
    import numpy as np
    peak=energy=0.
    overs=0
    for start in range(0,len(buf),65536):
        a=buf[start:start+65536]
        if reference is not None:a=np.subtract(a,reference[start:start+len(a)],dtype=np.float64)
        magnitude=np.abs(a)
        peak=max(peak,float(np.max(magnitude)))
        energy+=float(np.square(a,dtype=np.float64).sum())
        overs+=int(np.count_nonzero(magnitude>1))
    rms=math.sqrt(energy/buf.size)
    def db(x):
        return round(20*math.log10(x),4) if x else None
    return dict(sample_peak_dbfs=db(peak),rms_dbfs=db(rms),silent=peak==0,near_silent=peak<1e-5,overs=overs)


def discard(key):
    with _lock:
        item=_store.pop(key,None)
        if item is None:return 0
        item['timer'].cancel()
        item['pcm'].fill(0)
        return item['pcm'].nbytes


def purge():
    for key in list(_store):
        if _store[key]['until']<=time.monotonic():discard(key)


def retain(audio,identity):
    with _lock:
        purge()
        need(len(_store)<MAX_CLIPS,'Release a previous preview first')
        key=secrets.token_hex(16)
        timer=threading.Timer(TTL,discard,(key,))
        timer.daemon=True
        _store[key]=dict(pcm=audio,identity=identity,until=time.monotonic()+TTL,timer=timer)
        timer.start()
        return dict(handle=key,expires_in_seconds=TTL,bytes=audio.nbytes)


def lookup(key):
    need(key in _store,'Preview expired, released or from another MCP session')
    return _store[key]


def playback_gain(current, other):
    """Compute one gain per whole clip, never normalize the individual listening windows."""
    from preview_levels import integrated, weighted_energy
    need(current['identity'] == other['identity'], 'Choose aligned previews of the same input')
    for clip in (current, other):
        if 'levels' not in clip:
            pcm = clip['pcm']
            levels = metrics(pcm)
            need(not levels['near_silent'], 'No reliable level for a silent preview')
            levels['lufs'] = integrated(weighted_energy(pcm)) if len(pcm) >= 19200 else None
            clip['levels'] = levels
    a, b = current['levels'], other['levels']
    unit = 'lufs' if a['lufs'] is not None and b['lufs'] is not None else 'rms_dbfs'
    target = min(x[unit] - max(0, x['sample_peak_dbfs']) for x in (a, b))
    return round(target - a[unit], 4), unit


def stored(name,a):
    with _lock:
        purge()
        if name=='render_status':
            return dict(count=len(_store),max_count=MAX_CLIPS,bytes=sum(v['pcm'].nbytes for v in _store.values()),
                        handles=[dict(handle=k,expires_in_seconds=max(0,round(v['until']-time.monotonic(),2)))
                                 for k,v in _store.items()]),[]
        if name=='compare_renders':
            x,y=lookup(a['before']),lookup(a['after'])
            need(x['identity']==y['identity'],'Choose the same saved source, media, track, start, length and preroll')
            before,after=metrics(x['pcm']),metrics(y['pcm'])
            def delta(k):
                if before[k] is not None and after[k] is not None:return round(after[k]-before[k],4)
            return dict(before=before,after=after,difference=metrics(y['pcm'],x['pcm']),
                        rms_delta_db=delta('rms_dbfs'),peak_delta_db=delta('sample_peak_dbfs')),[]
        key=a['handle']
        if name=='release_render':
            amount=discard(key)
            return dict(released=bool(amount),bytes=amount),[]
        from live_audio import encode_window
        start=round(a.get('offset',0)*RATE)
        clip=lookup(key)
        buf=clip['pcm'][start:start+round(a.get('seconds',1)*RATE)]
        need(len(buf)>0,'Start lies outside the preview')
        if 'match_to' in a:
            gain,unit=playback_gain(clip,lookup(a['match_to']))
            buf=buf*(10**(gain/20))
        info,wav=encode_window(key,RATE,2,buf.astype('<f4',copy=False).tobytes())
        data=json.loads(info['text'])
        data.pop('host_peak',None)
        if 'match_to' in a:
            data.update(match_gain_db=gain,match_method=unit)
        data.update(scope='independent_preview',offset=start/RATE,released=False)
        if a.get('release'):data['released']=bool(discard(key))
        return data,[wav]


def page(rows,a):
    offset=a.get('offset',0)
    return dict(total=len(rows),offset=offset,items=rows[offset:offset+a.get('limit',50)])


def execute(name,a):
    validate(a,TOOLS[name]['inputSchema'])
    if name in ('listen_render','render_status','release_render','compare_renders'):
        return stored(name,a)
    path=oa.local(a['source'],oa.SOURCES)
    digest=oa.fingerprint(path)
    meta=dict(scope='independent_preview',source_sha256=digest,live_host=False)
    if path.suffix.lower() in ('.cpr','.npr'):
        meta['fidelity']=dict(native_mixdown=False,host_playback_verified=False,
            unverified=['VariAudio','AudioWarp','automation','sidechains','FX sends and returns','groups','master bus'],
            guidance='Check render_chain and warnings. Do not silently substitute dry audio. For native processing use verified Render in Place or a host export. For final Stereo Out use mixdown preflight and verify the exported file.')
    if name=='render_sources':
        return dict(meta,**page(oa.track_index(path),a)),[]
    need(digest==a['source_sha256'].lower(),'Source changed. Repeat render_sources.')
    tracks={t['track_id']:t for t in oa.track_index(path)}
    ids=[a['track_id'],*a.get('sum_tracks',[])]
    need(len(set(ids))==len(ids) and all(k in tracks for k in ids),'Missing or duplicate track. Repeat render_sources.')
    if 'post_fader' in a or 'preview_layout' in a:
        need(path.suffix.lower() not in oa.AUDIO and all(tracks[k]['type']=='audio' for k in ids),
             'Layout and post-fader modeling require saved CPR/NPR audio tracks')
    if len(ids)>1:
        need('post_fader' in a and set(a['post_fader'])=={'pan_law'} and not a.get('effects') and
             not a.get('changes'),
             'Sum requires explicit pan_law and each saved channel. No shared pan, fader or effect overrides.')
        need(a['seconds']<=8,'Choose at most eight seconds for a track sum')
    if name in ('render_chain','render_parameters'):
        return one(name,a,path,digest,tracks[ids[0]],meta)
    buf=None
    members=[]
    identities=[]
    for k in ids:
        item,signal,identity,images=one(name,a,path,digest,tracks[k],dict(meta))
        identities.append(identity)
        if len(ids)==1:
            meta=item
            buf=signal
        else:
            members.append(dict(track=item['track'],channel=item['channel'],chain=item['chain'],
                                post_fader=item['post_fader'],metrics=item['metrics'],
                                material=item['material'],input_trim_db=item.get('input_trim_db'),warnings=item['warnings']))
            if buf is None:buf=signal.astype('float64')
            else:buf+=signal
    if members:
        import numpy as np
        need(np.isfinite(buf).all() and np.abs(buf).max()<=np.finfo('float32').max,'Summed signal outside sample range')
        need(oa.fingerprint(path)==digest,'Source changed during sum. No result retained.')
        buf=buf.astype('float32')
        meta.update({k:item[k] for k in ('start','seconds','preroll','rate','channels','frames')})
        meta.update(members=members,metrics=metrics(buf),stage='static_post_fader_sum',
                    warnings=['Selected tracks summed without automation, sends, routing or bus processing.'])
    if a.get('levels') or 'post_fader' in a:
        from preview_levels import measure
        meta['levels']=measure(buf)
    meta.update(retain(buf,tuple(identities)))
    return meta,images


def one(name,a,path,digest,track,meta):
    settings=a.get('post_fader')
    saved={} if (settings or (name=='render_chain' and a.get('chain')=='saved' and track['type']=='audio')) else None
    try:
        specs=oa.plan(path,track,a.get('chain','dry'),channel_info=saved)
    except ValueError as exc:
        if name!='render_parameters' or not 0<=a['slot']<100: raise
        # An unsupported insert layout need not prevent read-only inspection.
        specs=oa.plan(path,track,a.get('chain','dry'),inspect_slot=a['slot'])
        meta['partial_chain']=str(exc)[:320]
    specs+=oa.effects(a.get('effects',[]))
    if saved is not None:meta['channel']=saved
    alternate=a.get('preview_layout')
    original_widths=[]
    if alternate:
        need(not settings or settings.get('layout',alternate)==alternate,'Conflicting preview layouts')
        width=1 if alternate=='mono' else 2
        for spec in specs:
            original=spec.get('input_channels',2)
            need(original==spec.get('output_channels',2),
                 'Cannot replace a channel-converting insert arrangement for a layout comparison')
            original_widths.append(original)
            spec.update(input_channels=width,output_channels=width)
    slots={s['slot']:s for s in specs}
    need(len(slots)==len(specs),'Duplicate slot')
    import hashlib
    chain=[dict(slot=s['slot'],name=s['name'],cid=s['cid'],
                preset_sha256=hashlib.sha256(s['state']).hexdigest() if s['state'] else None) for s in specs]
    for spec,entry in zip(specs,chain):
        if spec.get('inspection_only'):
            entry.update(input_channels=None,output_channels=None,layout_verified=False)
            continue
        entry.update(input_channels=spec.get('input_channels',0 if spec['slot']==-1 else 2),
                     output_channels=spec.get('output_channels',2))
    for entry,original in zip(chain,original_widths):
        entry.update(saved_input_channels=original,saved_output_channels=original)
    meta.update(track=track,chain=chain)
    if name=='render_chain':return meta,[]
    if name=='render_parameters':
        need(a['slot'] in slots,'Invalid slot for this chain')
        rows=oa.execute_stage(slots[a['slot']],None,[],RATE,1,0,120,[],inspect=True)
        query=a.get('query','').casefold()
        return dict(meta,slot=a['slot'],inspection_only=True,**page([r for r in rows if query in r['name'].casefold()],a)),[]
    with _lock:
        purge()
        need(len(_store)<MAX_CLIPS,'Release a previous preview first')
    changes={}
    for edit in a.get('changes',[]):
        slot=edit['slot']
        need(slot in slots and edit['cid'].upper()==slots[slot]['cid'],'Wrong plugin or slot')
        targets=changes.setdefault(slot,{})
        need(edit['id'] not in targets,'Duplicate edit')
        targets[edit['id']]=edit
    import numpy as np
    start=round(a['start']*RATE)
    n=round(a['seconds']*RATE)
    pre=min(start,round(a.get('preroll',1)*RATE))
    observer=None
    if name=='render_display':
        need(sys.platform in ('win32','darwin'),'Native display observation requires Windows or macOS')
        target=slots.get(a['slot'])
        need(target and target['cid']==a['cid'].upper(),'Repeat render_chain and check slot and CID')
        phases=a.get('phases',['during'])
        need(phases and len(set(phases))==len(phases),'Choose distinct phases')
        at=round(a.get('at',a['seconds']/2)*RATE)
        need(0<at<n,'Choose a capture time strictly inside this preview')
        observer=dict(phases=phases,region=a.get('region'),at_frame=pre+at,preroll_frames=pre,
                      stop_ms=a.get('stop_ms',400))
    first=start-pre
    channels=2
    if specs and specs[0]['slot']!=-1:channels=specs[0].get('input_channels',2)
    requested=alternate or (settings and settings.get('layout'))
    if (alternate or settings) and not specs:
        channels={'mono':1,'stereo_balance':2}.get(requested,(saved or {}).get('panner_input_channels'))
        need(channels in (1,2),'Unknown track width. Choose a post_fader layout explicitly.')
    current=channels
    for spec in specs:
        need(current==spec.get('input_channels',2),
             f"{track['track_id']} slot {spec['slot']} needs {spec.get('input_channels',2)} channels, received {current}")
        current=spec.get('output_channels',2)
    if requested:
        need(current==(1 if requested=='mono' else 2),'Requested panner width does not match the insert output')
    elif settings and saved.get('panner_input_channels')!=current:
        raise ValueError('Saved panner width differs or is unknown. Verify the signal path and specify layout.')
    report=dict(events=0,linear_envelope_points=0,input_channels=channels,mono_on_stereo=False,stereo_media=False)
    audio,notes,bpm,warnings=oa.material(path,track,first,n+pre,RATE,channels=channels,report=report)
    meta['material']=report
    need(oa.fingerprint(path)==digest,'Source changed while reading')
    need(np.isfinite(audio).all(),'Non-finite source audio')
    # Match external media and preroll as well as the project file for A/B comparisons.
    if alternate:
        need(not report['stereo_media'],'Layout comparison is for mono media only')
        report['preview_layout']=alternate
        warnings.append('Explicit alternate preview layout. Saved project and plugin states remain unchanged.')
    # The same mono samples form a comparable input when the monitor width changes.
    original=audio
    if report['mono_on_stereo'] and not report['stereo_media']:
        original=np.ascontiguousarray(audio[:,:1])
    media=hashlib.sha256(memoryview(original).cast('B')).hexdigest()
    del original
    if 'input_trim_db' in a:
        need(track['type']=='audio','Input trim requires audio')
        audio*=10**(a['input_trim_db']/20)
        meta['input_trim_db']=a['input_trim_db']
    if report['mono_on_stereo']:
        warnings.append('Mono media feeds both sides of the stereo path at original level. Use input_trim_db for an explicit alternative.')
    if report['linear_envelope_points']:
        warnings.append('Linear event gain envelopes applied at source positions. Track automation is excluded.')
    for stage,report in zip(specs,chain):
        edits=list(changes.get(stage['slot'],{}).values())
        if observer is not None and stage is target:
            audio,delay=oa.execute_stage(stage,audio,notes,RATE,n+pre,first/RATE,bpm,edits,observer=observer)
            result=observer['result']
            meta['display']=dict(result,scope='isolated_offline_reproduction',live_host=False,
                slot=stage['slot'],cid=stage['cid'],preset_sha256=report['preset_sha256'],
                clock='input frames including preroll and latency flush, relative_seconds from preview start',
                channel=('stereo main bus' if report['input_channels']==report['output_channels']==2 else
                         f"{report['input_channels']}->{report['output_channels']} main bus"),same_instance_audio=not result['audio_fallback'],
                audition='Audio handle contains the resulting chain. Image shows only the selected insert.')
            if result['status']!='captured' or result.get('during_to_end')!='pixels_changed':
                warnings.append('Display unavailable, partial or refresh unverified. Do not infer silence or zero.')
        else:
            audio,delay=oa.execute_stage(stage,audio,notes,RATE,n+pre,first/RATE,bpm,edits)
        report.update(compensated_latency=delay,requested_changes=edits,
                      processing='paced_in_memory' if stage['slot']==-1 else 'offline')
    if settings:
        from preview_levels import post
        buf,model=post(audio[pre:],saved,settings)
        meta.update(stage='static_post_fader',post_fader=model)
        warnings=[v for v in warnings if not v.startswith('Isolated track before channel fader.')]
        warnings.append('Static pan/fader model only. No track automation, sends, routing, groups or mix bus. Project pan law unverified.')
    elif audio.shape[1]==1:
        buf=np.repeat(audio[pre:],2,axis=1)
        buf*=math.sqrt(.5)
        meta['monitor_conversion']='mono_to_stereo_equal_power_after_chain'
    else:
        buf=audio[pre:].copy()
    need(np.isfinite(buf).all(),'Non-finite preview after processing')
    level=metrics(buf)
    if level['silent']:warnings.append('No signal. Verify time range, media and instrument loading before interpreting this preview.')
    meta.update(start=start/RATE,seconds=n/RATE,preroll=pre/RATE,rate=RATE,channels=2,frames=n,
                metrics=level,warnings=warnings)
    return meta,buf,(str(path),digest,track['track_id'],start,n,pre,media),observer['images'] if observer is not None else []


def response(request):
    result=dict(jsonrpc='2.0',id=request['id'])
    try:
        p=request['params']
        with redirect_stdout(sys.stderr):
            data,media=execute(p['name'],p.get('arguments',{}))
        text=json.dumps(data,ensure_ascii=False,allow_nan=False)
        result['result']=dict(content=[dict(type='text',text=text)]+media,structuredContent=data)
    except Exception as exc:
        result['result']=dict(isError=True,content=[dict(type='text',text=str(exc) or 'Preview unavailable')])
    return result
