"""Discover, load, verify and audition instruments outside a live project."""
import re
import hashlib
from pathlib import Path
import tempfile
import wave
import fm8_voice
import instrument_catalog as cat
import instrument_api as api
from native_events import need
from plugin_state import parse_preset,MAX_STATE


def page(rows,q):
    start=q.get('offset',0)
    count=q.get('limit',40)
    return dict(total=len(rows),items=rows[start:start+count],next_offset=start+count if start+count<len(rows) else None)


def discover(q):
    rows=cat.inventory()
    result=dict(scope='installed_VST3',sources=['Steinberg VST3 cache','moduleinfo.json','REAPER VST3 cache'],
                offline=dict(metadata='available',instantiate='unverified',parameters='unverified',
                             presets='use instrument_presets',load='unverified',render='unverified'),
                live=dict(scope='not_connected',parameters='unverified',private_state='unsupported',
                          instructions='Use live_instrument_discover on an explicitly selected host.'))
    if q.get('source'):
        path=cat.local(q['source'])
        sha,instances=api.source_state(path,inventory=True)
        for i in instances:
            match=[x for x in rows if x['cid']==i.get('cid')]
            i['modules']=match
            if i.get('cid') and path.suffix.lower() in ('.cpr','.npr'):
                i['preset_id']=cat.locator(['instance',i['cid'],str(path),sha,i['track_id']])
            i['resolution']='unique' if len(match)==1 else 'ambiguous' if match else 'not_indexed'
        result.update(source_sha256=sha,instances=instances)
    result.update(page([x for x in rows if cat.matches(x,q)],q))
    return result


def probe(folder,info,state=None,changes=(),programs=True):
    data=api.run_host(folder,Path(info['plugin_path']),state,changes,identity=info['cid'],snapshot=True,programs=programs)
    saved=(folder/'edited.vstpreset').read_bytes()
    need(parse_preset(saved)[0]==info['cid'],'Unexpected captured plugin identity')
    return data,saved


def available(data):
    return [p for p in data['programs'] if p['name'].strip() and cat.norm(p['name']) not in
            ('<disabled>','<empty>','<none>','---') and p['selector']>=0 and p['count']>=2
            and not re.fullmatch(r'(?:midi channel \d+ )?prog(?:ram)? \d+',cat.norm(p['name']))]


def programs(info,data):
    by_id={r['id']:r for r in data['rows']}
    rows=[]
    for p in available(data):
        control=by_id.get(p['selector'])
        if not control or not control['writable']:continue
        rows.append(dict(plugin=data['plugin'],vendor=data['vendor'],format='vst3_program',
            origin='program',cid=info['cid'],preset_id=cat.program_key(info,p),
            library=p['bank'],internal_name=p['name'],file_name=None,category=None,
            list_id=p['list_id'],program_index=p['index'],selector_name=control['name'],
            normalized=p['index']/(p['count']-1),identity_verified=False))
    return rows


def probe_info(q):
    info=cat.select(cat.inventory(),q['cid'],q.get('plugin_path'))
    with tempfile.TemporaryDirectory(prefix='qd-probe-') as tmp:
        data,state=probe(Path(tmp)/'probe',info)
        captured=hashlib.sha256(state).hexdigest()
        names=programs(info,data)
        return dict(scope='isolated_default',instrument=info,processor_version=data['version'],
            snapshot_sha256=captured,parameters=len(data['rows']),reported_writable=sum(r['writable'] for r in data['rows']),
            public_programs=len(names),reported_slots=len(data['programs']),
            offline=dict(instantiate='verified',enumerate_parameters='verified',snapshot='verified',
                         load_program='available' if names else 'not_exposed',edit='unverified',render='unverified'),
            live=dict(status='unverified',private_state='unsupported'),
            default_id=cat.locator(['initial',info['cid'],info['plugin_version']]))


def presets(q):
    role=q.get('role','instrument')
    need(role=='instrument' or not (q.get('programs') or q.get('origin')=='program'),
         'Public program lookup requires the instrument role')
    rows=cat.inventory() if role=='instrument' else cat.inventory(include_effects=True)
    if role=='effect':
        rows=[row for row in rows if not cat.is_instrument(row)]
    results,bad=cat.search(rows,q) if q.get('origin')!='program' else ([],0)
    if q.get('programs') or q.get('origin')=='program':
        need(q.get('cid'),'Choose a CID before instantiating an instrument for program discovery')
        info=cat.select(rows,q['cid'],q.get('plugin_path'))
        with tempfile.TemporaryDirectory(prefix='qd-programs-') as temp:
            data,_=probe(Path(temp)/'programs',info)
            results.extend(r for r in programs(info,data) if cat.matches(r,q))
    return dict(**page(results,q),skipped_invalid=bad,scope='local_files_and_requested_programs',
                note='File labels and embedded names may differ. Use instrument_load to verify instruments. '
                     'For REAPER check the exact catalog name and use reaper_preview or reaper_fx with a .vstpreset ID.')


def state_key(state):
    identity,chunks=parse_preset(state)
    if identity in cat.VOICE_ADAPTERS:
        codec=cat.VOICE_ADAPTERS[identity]
        return codec.identify(codec.voice(chunks[b'Comp'],True))
    comp=chunks[b'Comp']
    # Pianoteq 6 rewrites the length-prefixed save date in this exact state layout.
    # Preserve every byte of the actual file, including the date. Normalize only for comparison.
    if identity=='5653545074366D7069616E6F74657120' and comp[:4]==b'VstW' and comp[32:36]==b'Pt6m':
        import re
        if comp[212:216]==b'XFTP' and comp[220:224]==b'\x0a\0\0\0' and comp[238:256].startswith(b'Pianoteq STAGE 6.') and re.fullmatch(rb'\d{4}/\d\d/\d\d',comp[224:234]):
            comp=comp[:224]+b'0000/00/00'+comp[234:]
    return None,cat.hashdata(comp)


def fm_identity(requested,actual):
    a=fm8_voice.voice(parse_preset(requested)[1][b'Comp'],True)
    b=fm8_voice.voice(parse_preset(actual)[1][b'Comp'],True)
    if a==b:return
    # FM8 can migrate a 206 voice to 207, append 84 bytes and normalize one float.
    off=12
    for _ in range(4):
        off+=4+fm8_voice.uint(a,off)
        need(off<len(a),'Invalid FM8 name table')
    off+=12
    need(a[4:8]==bytes([206,0,0,0]) and b[4:8]==bytes([207,0,0,0]) and len(b)==len(a)+84 and
         a[8:off]==b[8:off] and b[off:off+4]==bytes.fromhex('00000041') and a[off+4:]==b[off+4:len(a)],'Unverified FM8 voice migration')


def open_preset(q):
    token=cat.decode(q['preset_id'])
    kind,identity=token[:2]
    info=cat.select(cat.inventory(),identity,q.get('plugin_path'))
    dest=Path(q['destination']).expanduser()
    need(dest.is_absolute() and not dest.as_posix().startswith('//') and not dest.exists() and not dest.is_symlink(),'Choose a new absolute local output file')
    dest=cat.local(dest.parent)/dest.name
    native=dest.suffix.lower() in ('.cpr','.npr')
    need(native or dest.suffix.lower()=='.vstpreset','Expected .vstpreset, .cpr or .npr')
    if native:
        need(all(q.get(k) for k in ('target','target_sha256','target_track_id')),'Identify the target project and track with instrument_discover first')
        target=cat.local(q['target'])
        sha,(instance,_)=api.source_state(target,q['target_track_id'])
        need(q['target_sha256']==sha and instance['cid']==identity and target.suffix.lower()==dest.suffix.lower(),'Target SHA, project format or instrument mismatch')
    else:
        need(not any(k in q for k in ('target','target_sha256','target_track_id')),'Target fields require a native project destination')
    method='exact_component'
    program=None
    label=None
    with tempfile.TemporaryDirectory(prefix='qd-load-') as tmp:
        t=Path(tmp)
        edits=[]
        if kind in (*cat.FILE_ADAPTERS,'.vstpreset','instance'):
            path=cat.local(token[2])
            if kind=='instance':
                sha_in,(instance,requested)=api.source_state(path,token[4])
                need(path.suffix.lower() in ('.cpr','.npr') and sha_in==token[3] and instance['cid']==identity,'Saved instrument changed')
            else:
                need(path.suffix.lower()==kind and path.stat().st_size<=MAX_STATE,'Invalid input')
                raw=path.read_bytes()
                need(cat.hashdata(raw)==token[3],'Preset bytes changed. Search again.')
                label=path.name
                if kind in cat.FILE_ADAPTERS:
                    codec=cat.FILE_ADAPTERS[kind]
                    need(identity==codec.CID and len(raw)<=codec.LIMIT,'Incorrect instrument or oversized voice')
                    _,initial=probe(t/'blank',info,programs=False)
                    requested=codec.adapt(raw,initial)
                else:requested=raw
        elif kind in ('initial','program'):
            need(info['plugin_version']==token[2],'Plugin version changed. Probe again.')
            data,requested=probe(t/'blank',info)
            if kind=='program':
                match=[p for p in available(data) if cat.program_key(info,p)==q['preset_id']]
                need(len(match)==1,'Program no longer uniquely available')
                program=match[0]
                edits=[(program['selector'],program['index']/(program['count']-1))]
                method='public_program_readback'
        else:raise ValueError('Unknown preset locator')
        need(parse_preset(requested)[0]==identity,'Preset CID does not match instrument')
        first,saved=probe(t/'load',info,requested,edits,programs=bool(program))
        fresh,reopened=probe(t/'reload',info,saved,programs=bool(program))
        internal,h=state_key(saved)
        if not program:
            need(state_key(reopened)==(internal,h),'State changed on reload. Preset identity cannot be proven from a volatile state.')
        if program:
            for actual in (first,fresh):
                need(program in available(actual),'Program list changed')
                row=next(r for r in actual['rows'] if r['id']==edits[0][0])
                need(abs(row['value']-edits[0][1])<1e-5 and cat.norm(row['display'])==cat.norm(program['name']),
                     'Program name or selector unverified')
            internal=program['name']
            method='public_program_bank_index_name_and_reloaded_selector'
        elif identity==fm8_voice.CID:
            fm_identity(requested,saved)
            method='FM8_voice_and_internal_name'
        else:
            need(state_key(requested)==(internal,h),'Component state was rewritten. Cannot prove preset identity')
            if parse_preset(requested)[1][b'Comp']!=parse_preset(saved)[1][b'Comp']:
                method='exact_component_except_Pianoteq_save_date'
        if native:
            api.write_result(target,dest,q['target_track_id'],sha,saved)
        else:
            api.write_exclusive(dest,lambda tmp:tmp.write_bytes(saved))
        newsha,(selected,state)=api.source_state(dest,q.get('target_track_id'))
        need(state_key(state)==(internal if identity in cat.VOICE_ADAPTERS else None,h),'Destination state mismatch')
        return dict(scope='saved_copy',verified=True,identity_check=method,plugin=first['plugin'],cid=identity,
                    file_name=label,internal_name=internal,component_fingerprint=h,
                    source=str(dest),source_sha256=newsha,track_id=selected['track_id'],
                    parameter_count=len(fresh['rows']),next='saved_instrument_parameters')


def audition(q,ram=False):
    import numpy as np
    import mcp_render as mr
    import offline_audio
    path=cat.local(q['source'])
    sha,(instance,state)=api.source_state(path,q['track_id'])
    need(sha==q['source_sha256'] and instance['cid']==q['cid'],'File or instrument changed')
    rate=mr.RATE
    frames=round(q['seconds']*rate)
    from instrument_stream import sequence
    points,cc,pre,bpm,warnings=sequence(path,q,frames,rate)
    spec=dict(slot=-1,name=instance.get('plugin') or instance.get('slot_name') or 'Synth',
              cid=instance['cid'],state=state,plugin_path=q.get('plugin_path'))
    edits=q.get('changes',[])
    if edits:
        need(len(set(r['id'] for r in edits))==len(edits),'Duplicate preview edit')
        with tempfile.TemporaryDirectory(prefix='qd-check-') as t:
            data=api.run_host(Path(t)/'params',api.resolve_module(instance['cid'],q.get('plugin_path')),state)
            params={r['id']:r for r in data['rows']}
            for edit in edits:
                row=params.get(edit['id'])
                need(row and row['writable'] and not row['program_change'] and
                     row['name']==edit['name'] and row['unit']==edit['unit'] and abs(row['value']-edit['before'])<1e-6,
                     'Preview parameter changed. Re-enumerate.')
    need(not ram or frames*8<=256*1024**2,
         'RAM preview exceeds 256 MiB. Use CLI instrument.audition with destination for continuous streaming.')
    pcm=np.empty((frames,2),dtype='<f4') if ram else None
    from collections import Counter
    import math
    peak=power=0.
    overs=written=0
    skip=pre

    def render(file):
        def consume(block):
            nonlocal skip,written,peak,power,overs
            if skip:
                n=min(len(block),skip)
                skip-=n
                block=block[n:]
            if not len(block):return
            need(np.isfinite(block).all(),'Nonfinite audio')
            magnitude=np.abs(block)
            peak=max(peak,float(magnitude.max()))
            power+=float(np.square(block,dtype=np.float64).sum())
            overs+=int(np.count_nonzero(magnitude>1))
            if pcm is not None:pcm[written:written+len(block)]=block
            if file is not None:file.writeframesraw((np.clip(block,-1,1)*32767).round().astype('<i2').tobytes())
            written+=len(block)
        _,latency=offline_audio.execute_stage(spec,None,points,rate,frames+pre,0,bpm,edits,controls=cc,consume=consume)
        need(written==frames and offline_audio.fingerprint(path)==sha,'Incomplete audio or source changed')
        return latency

    if q.get('destination'):
        out=Path(q['destination'])
        need(out.is_absolute() and out.suffix.lower()=='.wav' and not out.as_posix().startswith('//'),'Choose a new local WAV')
        def write(tmp):
            nonlocal delay
            with wave.open(str(tmp),'wb') as file:
                file.setparams((2,2,rate,0,'NONE',''))
                delay=render(file)
        delay=0
        api.write_exclusive(out,write)
    else:delay=render(None)
    def db(x):return round(20*math.log10(x),4) if x else None
    metrics=dict(sample_peak_dbfs=db(peak),rms_dbfs=db(math.sqrt(power/(2*written))),
                 silent=peak==0,near_silent=peak<1e-5,overs=overs)
    if not peak:warnings.append('No signal. Verify the library, MIDI channel, range and sampler preroll.')
    if cc:warnings.append('Mapped CC points sent to VST3. Compare audio to check whether the loaded patch uses each controller.')
    result=dict(scope='isolated_reloaded_instrument',live_host=False,source_sha256=sha,cid=instance['cid'],
                rate=rate,channels=2,frames=frames,seconds=frames/rate,preroll=pre/rate,compensated_latency=delay,
                continuous_instance=True,midi_source='saved_track' if q.get('from_track') else 'request',
                notes_sent=len(points)//2,cc_points=len(cc),cc_by_controller=dict(Counter(str(p[1]) for p in cc)),
                metrics=metrics,preview_only_changes=edits,warnings=warnings)
    if q.get('destination'):result['wav']=str(out)
    if ram:
        result.update(mr.retain(pcm,('audition',rate,frames,pre,float(bpm),tuple(points))))
    return result
