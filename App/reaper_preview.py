"""Short, non-destructive previews of a saved REAPER arrangement."""
from pathlib import Path
import json
import tempfile

from mcp_mixdown import digest, local, need
import reaper_render
from reaper_preset_library import LibraryPreset
from reaper_project import Document, compose, local_rpp, read_project, sha, val
from reaper_timeline import seconds

RATE = 48000
MODES = ('mix', 'bus', 'track', 'dry', 'instrument')


class MissingInput(ValueError):
    """The source has no suitable local item for an isolated audition."""


def select_range(doc, q):
    """Calculate the audible window in sample frames, with an independent warm-up."""
    selectors = sum(key in q for key in ('bars', 'clip_id', 'region_id'))
    need(selectors + int('start' in q or 'end' in q) <= 1, 'Choose only one range')
    track = q.get('track')
    if 'bars' in q:
        times = seconds(doc, q['bars'])
        need(len(times) == 2, 'Choose start and exclusive end')
        start, end = times
    elif 'clip_id' in q or 'region_id' in q:
        kind = 'clip' if 'clip_id' in q else 'region'
        key = q[kind + '_id']
        row = doc.idx.rows.get(key) if isinstance(key, str) else None
        need(row and row.kind == kind, 'Choose a current '+kind+' ID')
        if kind == 'clip':
            need(track is None or row.track == track, 'Clip belongs to another track')
            track = row.track
            start = val(row.values.get('POSITION'), 0, 86400)
            end = start + val(row.values.get('LENGTH'), 0, 86400)
        else:
            start, end = row.values['position_seconds'], row.values['end_seconds']
    else:
        start = val(q.get('start', 0), 0, 86400)
        end = q.get('end', start + 4)
    left = round(RATE * val(start, 0, 86400))
    right = round(RATE * val(end, 0, 86400))
    need(left < right, 'Expected a positive preview duration')
    tail = round(RATE * val(q.get('tail', 0), 0, 10))
    pre = min(left, round(RATE * val(q.get('preroll', 2), 0, 30)))
    need(right + tail - left <= 30 * RATE, 'Choose up to 30 seconds including the tail')
    return track, left, right, pre, tail


def isolated_chain(doc, track):
    """Use just the online VST instrument. Never bypass the generator along with effects."""
    from reaper_fx import plain_slot, slot_state
    instruments = [r for r in doc.idx.rows.values() if r.track == track and r.kind == 'fx'
                   and r.values['name'].startswith(('VSTi: ', 'VST3i: '))]
    need(len(instruments) == 1, 'Select a track with one VST instrument')
    slot = instruments[0]
    plain_slot(doc, slot.id, slot.values['name'])
    need(not slot.values['bypass'], 'Selected instrument is bypassed')
    return (b'    <FXCHAIN\n      SHOW 0\n      BYPASS 0 0 0\n' +
            slot_state(doc, slot.id).rstrip(b'\r\n') + b'\n      WAK 0 0\n    >\n')


def prepare(doc, track, mode, clip_id, *, probe_state=None):
    """Only the in-memory preview copy is altered. Preserve project timing and media paths."""
    need(mode in MODES, 'Unknown monitoring mode')
    if track is not None or mode != 'mix':
        need(isinstance(track, str) and track in doc.track_ids, 'Choose a current track')
    edits = []

    def drop(block):
        edits.append((block.start, block.end + 1, b''))

    def remove_fields(block, names):
        for name in names:
            edits.extend((i, i + 1, b'') for i in block.fields.get(name, []))

    if mode == 'mix':
        return doc.patch(edits)
    direct = mode != 'bus'
    if direct:
        # Route the selected track directly to a clean master. Retain its own
        # volume, pan and automation only for the post-fader track mode.
        for block in doc.root.children:
            if block.name in (b'MASTERFXLIST', b'MASTERVOLENV2', b'MASTERPANENV2', b'MASTERMUTEENV',
                              b'MASTERWIDTHENV2', b'FXCHAIN'):
                drop(block)
        remove_fields(doc.root, (b'MASTER_VOLUME', b'MASTER_PANMODE', b'MASTERMUTESOLO'))
    for key, node in doc.track_ids.items():
        if direct and key != track:
            drop(node)
            continue
        remove_fields(node, (b'MUTESOLO',))
        muted = 0 if key == track else int(doc.args(node, 'MUTESOLO', [b'0'])[0])
        solo = 2 if key == track and mode == 'bus' else 0
        header = b'    MUTESOLO %d %d 0\n' % (muted, solo)
        if direct:
            remove_fields(node, (b'ISBUS', b'AUXRECV', b'MAINSEND', b'HWOUT'))
            header += b'    MAINSEND 1 0\n'
        if mode in ('dry', 'instrument'):
            # A REAPER track may contain both audio and MIDI. Keep only the
            # requested source type so existing audio cannot mask a silent synth.
            kind = 'WAVE' if mode == 'dry' else 'MIDI'
            keep = {doc.blocks[r.id] for r in doc.idx.rows.values()
                    if r.kind == 'clip' and r.track == key and (not clip_id or r.id == clip_id)
                    and r.values.get('source_type') == kind}
            if not keep:
                raise MissingInput(f'Choose a {kind} item or use track mode for mixed sources.')
            for item in node.find(b'ITEM'):
                if item not in keep:
                    drop(item)
                else:
                    need(not item.find(b'TAKEFX'), 'Use track mode to retain take FX.')
            remove_fields(node, (b'VOLPAN', b'FX'))
            for block in node.children:
                if block.name == b'FXCHAIN' or block.name.startswith((b'VOLENV', b'PANENV', b'MUTEENV', b'WIDTHENV')):
                    drop(block)
            if probe_state is not None:
                from reaper_presets import chain
                header += b'    <FXCHAIN\n'+chain(probe_state)+b'    >\n'
            elif mode == 'instrument':
                header += isolated_chain(doc, track)
        elif key == track and clip_id:
            for item in node.find(b'ITEM'):
                if item is not doc.blocks[clip_id]:
                    drop(item)
        edits.append((node.start + 1, node.start + 1, header.replace(b'\r\n', b'\n').replace(b'\n', doc.nl)))
    return doc.patch(edits)


def midi_evidence(doc, track, clip_id, warnings):
    """Report source data separately from the unknown mapping inside a sampler."""
    clips = {r.id for r in doc.idx.rows.values()
             if r.kind == 'clip' and r.track == track and r.values.get('source_type') == 'MIDI'
             and (not clip_id or r.id == clip_id) and not r.values.get('mute')}
    notes = [r.values for r in doc.idx.rows.values() if r.kind == 'note'
             and r.values['clip_id'] in clips and not r.values['muted']]
    if clips and not notes:
        warnings.append('No readable unmuted source notes. Check takes, item mute and MIDI data.')
    instruments = [r for r in doc.idx.rows.values() if r.track == track and r.kind == 'fx'
                   and r.values['name'].startswith(('VSTi: ', 'VST3i: '))]
    if notes and not any(not r.values.get('bypass', 1) and not r.values.get('offline', 1) for r in instruments):
        warnings.append('No active VST instrument found on this MIDI track. Check sends or use bus/mix.')
    pitches = [n['pitch'] for n in notes]
    return dict(scope='source_items_before_time_selection', unmuted_source_notes=len(notes),
                channels=sorted({n['channel'] for n in notes}),
                pitch_range=[min(pitches), max(pitches)] if pitches else None)


def temporary_slot(doc, q, track, render, timeout):
    """Resolve an audition override without writing a project beside the original."""
    from reaper_fx import parameter_changes, plain_slot, slot_job, slot_state
    from reaper_presets import load
    need(q.get('mode') != 'dry', 'Dry previews do not use plug-ins')
    rid = q.get('fx_id')
    row = doc.idx.rows.get(rid) if isinstance(rid, str) else None
    need(row and row.kind == 'fx' and row.track == track and row.values.get('bypass') == 0,
         'Select an active FX slot on the preview track')
    name = row.values['name']
    if q.get('mode') == 'instrument':
        need(name.startswith(('VSTi: ', 'VST3i: ')), 'Select the instrument slot')
    _, _, _, block = plain_slot(doc, rid, name)
    state = slot_state(doc, rid)
    changes = parameter_changes(q['changes']) if 'changes' in q else []
    preset = None
    if not changes:
        state, preset = load(q, name, state)
    if not render:
        return doc
    if changes or preset:
        exe = reaper_render.executable()
        need(exe, 'Install REAPER to audition plug-ins')
        info, saved = slot_job(exe, 'set', name, state, changes, timeout, preset=preset)
        for index, label, _, value in changes:
            param = info['parameters'][index]
            need(param['name'] == label and abs(param['normalized'] - value) < 1e-5,
                 'Parameter change was not accepted')
        state = slot_state(saved, 'track-1/fx0')
    edits = [(block.start, block.end+1, state)]
    if isinstance(preset, LibraryPreset):
        edits.append(preset.name_edit(doc, rid))
    return Document(doc.patch(edits))


def standalone(q, folder, render, timeout):
    from reaper_fx import lua_string, slot_job
    from reaper_presets import chain, unpack, selection
    name, phrase = q.get('name'), q.get('phrase')
    need(q.get('mode') == 'instrument' and isinstance(name, str)
         and name.startswith(('VSTi: ', 'VST3i: ')), 'Use instrument mode with the exact catalog name')
    lua_string(name)
    need(type(phrase) is dict and phrase.get('type') == 'midi', 'Supply a MIDI phrase')
    need(not q.keys() & {'track','source','source_sha256','fx_id','bars','clip_id','region_id','start','end'},
         'Standalone phrases do not use project addresses')
    bpm = val(q.get('bpm', 120), 20, 400)
    item = dict(phrase, position_seconds=0)
    raw, doc, _ = compose([dict(name='Preview', items=[item])], bpm)
    end, = (r.values['LENGTH'] for r in doc.idx.rows.values() if r.kind == 'clip')
    need(end + val(q.get('tail', 0), 0, 10) <= 30, 'Choose a shorter phrase')
    identity = sha(json.dumps([bpm, item], sort_keys=True).encode())
    changes = []
    if 'changes' in q:
        from reaper_fx import parameter_changes
        changes = parameter_changes(q['changes'])
    if 'preset' in q or 'preset_id' in q:
        file, data = selection(q, name)
        if file.suffix.lower() == '.rfxchain':
            need(unpack(data)[0] == name, 'Preset belongs to another plug-in')
        elif file.suffix.lower() == '.vstpreset':
            from plugin_state import parse_preset
            need(name.startswith('VST3i: '), 'Select a VST3 instrument for this preset')
            parse_preset(data)
    if render:
        exe = reaper_render.executable()
        need(exe, 'Install REAPER to audition an instrument')
        from reaper_fx import slot_state
        info, saved = slot_job(exe, 'add', name, None, changes, timeout)
        for index, _, _, value in changes:
            need(abs(info['parameters'][index]['normalized'] - value) < 1e-5, 'Parameter was not accepted')
        state = slot_state(saved, 'track-1/fx0')
        at = doc.track_ids['track-1'].end
        raw = doc.patch([(at, at, b'    <FXCHAIN\n'+chain(state)+b'    >\n')])
    path = folder/'phrase.rpp'
    path.write_bytes(raw)
    return path, identity, end


def preview(q, *, ram=False):
    allowed = {'op', 'source', 'source_sha256', 'action', 'mode', 'track', 'clip_id', 'region_id',
               'bars', 'start', 'end', 'preroll', 'tail', 'trusted', 'destination', 'timeout_seconds',
               'phrase', 'bpm', 'name', 'fx_id', 'changes', 'preset_id', 'preset', 'preset_sha256', 'render_delay'}
    need(q.keys() <= allowed, 'Unknown preview field')
    action = q.get('action', 'check')
    need(action in ('check', 'render', 'probe'), 'Choose check, render or probe')
    need(q.get('mode', 'mix') in MODES, 'Unknown monitoring mode')
    render = action == 'render'
    need(action == 'check' or q.get('trusted') is True, 'Only preview trusted projects and plug-ins')
    choices = {'preset', 'preset_id'} if action == 'probe' else {'preset', 'preset_id', 'changes'}
    need(('preset' in q) == ('preset_sha256' in q) and len(q.keys() & choices) <= 1,
         'Choose a preset with its fingerprint or parameter changes')
    if action == 'probe':
        from reaper_probe import probe
        return probe(q, ram=ram)
    dest = None
    if 'destination' in q:
        dest = local(q['destination'], ('.wav',))
        need(not dest.exists(), 'Choose a new WAV file')
    need(not render or ram or dest, 'Provide a new WAV destination for CLI previews')
    timeout = val(q.get('timeout_seconds', 90), 5, 300, True)
    # A standalone check has no plug-in chunk yet. Plan the same delay as the render.
    if 'render_delay' in q or 'phrase' in q:
        q = dict(q, render_delay=reaper_render.render_delay(q, timeout, 'phrase' in q))
    if 'phrase' in q:
        with tempfile.TemporaryDirectory(prefix='qqd-phrase-') as tmp:
            source, identity, end = standalone(q, Path(tmp), render, timeout)
            args = dict(q, track='track-1', end=end, source_sha256=digest(source))
            if q.keys() & {'preset', 'preset_id', 'changes'}:
                args['fx_id'] = 'track-1/fx0'
            result = run_preview(args, source, dest, ram, timeout, identity)
            result.pop('source_sha256')
            result.update(phrase_sha256=identity, name=q['name'])
            return result
    need(not q.keys() & {'name','bpm'}, 'Supply a phrase for a standalone audition')
    return run_preview(q, local_rpp(q.get('source')), dest, ram, timeout)


def run_preview(q, source, dest, ram, timeout, phrase=None):
    mode = q.get('mode', 'mix')
    action = q.get('action', 'check')
    render = action == 'render'
    raw = read_project(source)
    signature = sha(raw)
    need(signature == q.get('source_sha256'), 'Project changed. Read the current RPP.')
    doc = Document(raw)
    track, left, right, pre, tail = select_range(doc, q)
    override = bool(q.keys() & {'changes', 'preset', 'preset_id'})
    need(('fx_id' in q) == override, 'Pair fx_id with a preset or parameter changes')
    if override and (not phrase or (render and 'changes' not in q)):
        doc = temporary_slot(doc, q, track, render, timeout)
    data = raw if phrase and not render else prepare(doc, track, mode, q.get('clip_id'))
    result = dict(scope='saved_rpp_preview', mode=mode, track=track, sample_rate=RATE, live_host=False,
                  start=left/RATE, end=(right+tail)/RATE, preroll=pre/RATE, tail=tail/RATE,
                  frames=right+tail-left, source_sha256=signature, preview_only_override=override)
    with tempfile.TemporaryDirectory(prefix='qqd-preview-', dir=dest.parent if dest else None) as folder:
        wav = Path(folder)/'pass.wav'
        job = dict(action=action, source=str(source), source_sha256=signature, destination=str(wav),
                   start=(left-pre)/RATE, end=(right+tail)/RATE, sample_rate=RATE,
                   trusted=render, timeout_seconds=timeout)
        if 'render_delay' in q:
            job['render_delay'] = q['render_delay']
        info = reaper_render.execute(job, preview_bytes=data)
        for key in ('warnings', 'ready', 'blocking', 'media_count', 'missing_names', 'rendered', 'plugins_verified',
                    'extension_block', 'omitted_extensions', 'extension_comparison', 'render_delay'):
            if key in info:
                result[key] = info[key]
        if track and mode != 'dry' and (not phrase or render):
            result['midi'] = midi_evidence(doc, track, q.get('clip_id'), result['warnings'])
        if mode in ('track', 'dry', 'instrument'):
            result['warnings'].append('Direct path excludes other tracks, receives, parent buses and master FX.')
        if mode == 'track' and not info['items']:
            result['warnings'].append('This track has no local items. Use bus to hear receives or folder children.')
        if mode == 'mix' and q.get('clip_id'):
            result['warnings'].append('Clip sets the time range. All saved accompaniment remains audible.')
        if tail and not phrase and (not q.get('clip_id') or mode == 'mix'):
            result['warnings'].append('Tail extends the timeline. Following notes or items can also play.')
        if pre < left:
            result['warnings'].append('Earlier notes and controller state can need a longer preroll.')
        if not render:
            return result
        # Parameter edits and preset changes may differ. Compare only when the arrangement,
        # timeline, item data, media versions and the monitored track are otherwise unchanged.
        arrangement = phrase
        if not arrangement:
            slots = [block for node in doc.track_ids.values() for block in node.find(b'FXCHAIN')]
            arrangement = sha(doc.patch([(b.start, b.end+1, b'') for b in slots]))
        identity = ('reaper', arrangement, info['media_identity'], track, q.get('clip_id'), left, right, pre, tail)
        return finish(result, wav, dest, ram, identity, pre, source)


def read_signal(wav, pre, frames, instrument):
    import numpy as np
    import soundfile as sf
    import mcp_render
    from preview_levels import measure
    pcm, rate = sf.read(wav, start=pre, frames=frames, dtype='float32', always_2d=True)
    need(rate == RATE and pcm.shape == (frames, 2) and np.isfinite(pcm).all(),
         'Unexpected preview length, channels or samples')
    metrics = mcp_render.metrics(pcm)
    metrics['integrated_lufs'] = measure(pcm)['combined']['integrated_lufs']
    metrics['full_scale_samples'] = int(np.count_nonzero(np.abs(pcm) >= 1 - 2**-23))
    # A sampler with no playable samples can emit a noise floor. Retain faint
    # audio for review, but don't count it as evidence of a working instrument.
    faint = metrics['near_silent'] or (instrument and metrics['sample_peak_dbfs'] < -80)
    return pcm, metrics, faint


def finish(result, wav, dest, ram, identity, pre, source):
    import soundfile as sf
    import mcp_render
    pcm, metrics, faint = read_signal(wav, pre, result['frames'], result['mode'] == 'instrument')
    result['metrics'] = metrics
    if faint:
        result['warnings'].append('Little or no signal. Check sample libraries, render_delay, mute, note range, MIDI channel and preroll.')
    if metrics['full_scale_samples']:
        result['warnings'].append('Full-scale samples detected. Check for clipping before use.')
    need(digest(source) == result['source_sha256'], 'Source changed during preview')
    if metrics['silent']:
        result.update(usable=False, delivered=False)
        return result
    if ram:
        result.update(mcp_render.retain(pcm, identity))
    if dest:
        try:
            final = wav.with_name('excerpt.wav')
            sf.write(final, pcm, RATE, subtype='PCM_24')
            need(sf.info(final).frames == len(pcm), 'Failed to write the complete preview')
            result.update(output=str(dest), output_sha256=digest(final))
            reaper_render.publish(final, dest)
        except Exception:
            if 'handle' in result:
                mcp_render.discard(result['handle'])
            raise
    return dict(result, usable=not faint, delivered=True)
