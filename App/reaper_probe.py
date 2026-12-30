"""On-demand, isolated checks for one trusted REAPER slot or instrument phrase."""
from pathlib import Path
import tempfile

from mcp_mixdown import digest, need
import mcp_render
from reaper_fx import ParameterError, parameter_changes, plain_slot, slot_job, slot_state
from reaper_presets import load
from reaper_preset_library import LibraryPreset
import reaper_render
from reaper_preview import MissingInput, RATE, prepare, read_signal, select_range, standalone
from reaper_project import Document, local_rpp, read_project, sha, val


def controls(info):
    # REAPER appends its own controls even for plug-ins with no public knobs.
    return [p for p in info['parameters'] if p['ident'].partition(':')[2] not in ('bypass','wet','delta')]


def matches(before, after):
    a, b = controls(before), controls(after)
    return len(a) == len(b) and all(
        x['name'] == y['name'] and x['ident'] == y['ident'] and abs(x['normalized']-y['normalized']) < 1e-5
        for x, y in zip(a, b))


def rounded_readback(before, after, changes):
    """Only untouched controls may differ by a three-decimal display round trip."""
    left, right = before['parameters'], after['parameters']
    if len(left) != len(right):
        return
    targets = {i: value for i, _, _, value in changes}
    count, sample = 0, []
    for a, b in zip(left, right):
        if any(a[key] != b[key] for key in ('index', 'name', 'ident', 'display')):
            return
        index, x, y = a['index'], a['normalized'], b['normalized']
        if index in targets and abs(y-targets[index]) >= 1e-5:
            return
        if abs(x-y) < 1e-5:
            continue
        if index in targets or not a['display'].strip():
            return
        # One reading must be the other's rounded value, allowing for float32.
        if min(abs(x-round(y, 3)), abs(y-round(x, 3))) > 1e-7:
            return
        count += 1
        if len(sample) < 8:
            sample.append(dict(index=index, name=a['name'], display=a['display'], before=x, after=y))
    if count:
        return dict(count=count, sample=sample)


def write_trial(exe, info, state, changes, timeout):
    params = {p['index']:p for p in controls(info)}
    for index, label, old, new in changes:
        p = params.get(index)
        if not p or p['name'] != label or abs(p['normalized']-old) > 1e-6:
            raise ParameterError('Choose a current plug-in parameter and its original value.')
        if abs(old-new) < 1e-5:
            raise ParameterError('Choose a different value to test a write.')
    changed, saved = slot_job(exe, 'probe', info['name'], state, changes, timeout)
    need(changed['identifier'] == info['identifier'], 'Plug-in changed during parameter test')
    for i, label, _, new in changes:
        if (i >= len(changed['parameters']) or changed['parameters'][i]['name'] != label
                or abs(changed['parameters'][i]['normalized']-new) >= 1e-5):
            raise ParameterError('Parameter not retained or quantized.')
    return changed, slot_state(saved, 'track-1/fx0')


def audition(doc, job, track, mode, clip, state, pre, frames):
    data = prepare(doc, track, mode, clip, probe_state=state)
    with tempfile.TemporaryDirectory(prefix='qd-audio-') as temp:
        wav = Path(temp)/'probe.wav'
        info = reaper_render.execute(dict(job, destination=str(wav)), preview_bytes=data)
        pcm, metrics, faint = read_signal(wav, pre, frames, mode == 'instrument')
    check = dict(status='verified', metrics=metrics)
    if faint:
        check.update(status='review', reason='Little or no signal. Check notes, samples, channel and render_delay.')
    elif metrics['full_scale_samples']:
        check.update(status='review', reason='Full-scale samples. Check for clipping.')
    return check, pcm, info['media_identity']


def verify_slot(result, q, exe, timeout, state, changes):
    """Read one instance, then save and open the requested state again."""
    checks, name = result['checks'], result['name']
    stage = 'load'
    try:
        need(exe, 'Install REAPER or set QQ_DADDY_REAPER.')
        info, saved = slot_job(exe, 'probe' if state else 'add', name, state, [], timeout)
        original = state = slot_state(saved, 'track-1/fx0')
        checks['load'] = dict(status='verified', identifier=info['identifier'], reaper=info['reaper'])
        params = controls(info)
        checks['read_parameters'] = dict(status='verified' if params else 'not_exposed', count=len(params),
            sample=[dict(index=p['index'], name=p['name'], expect=p['normalized']) for p in params[:8]])
        selected = 'preset' in q or 'preset_id' in q
        result['audio_target'] = 'preset' if selected else 'changes' if changes else 'original'
        if changes:
            stage = 'write_parameters'
            # A preset is a separate trial against the original, never a fallback
            # for a failed write. Host failures and timeouts stop the job.
            try:
                changed = write_trial(exe, info, state, changes, timeout)
            except ParameterError as exc:
                checks[stage] = dict(status='failed', reason=str(exc))
                if not selected:
                    return
            else:
                checks[stage] = dict(status='verified', indices=[c[0] for c in changes])
                if not selected:
                    info, state = changed
        if selected:
            stage = 'preset'
            candidate, preset = load(q, name, state)
            loaded, saved = slot_job(exe, 'probe', name, candidate, [], timeout, preset=preset)
            need(info['identifier'] == loaded['identifier'], 'Plug-in changed while loading preset')
            applied = slot_state(saved, 'track-1/fx0')
            check = dict(status='verified', parameters_changed=not matches(info, loaded),
                         state_changed=state.splitlines() != applied.splitlines())
            if isinstance(preset, LibraryPreset):
                check.update(format='reaper', name=preset.name)
            else:
                check['format'] = 'vstpreset' if preset is not None else 'RfxChain'
                if not check['parameters_changed']:
                    check.update(status='review', reason='No public parameter changed. Verify against the original sound.')
            checks[stage] = check
            info, state = loaded, applied
        stage = 'reload'
        reopened, saved = slot_job(exe, 'probe', name, state, [], timeout)
        need(info['identifier'] == reopened['identifier'], 'Plug-in identity changed on reload')
        after = slot_state(saved, 'track-1/fx0')
        checks[stage] = dict(status='verified', state_identical=state.splitlines() == after.splitlines())
        if not matches(info, reopened):
            checks[stage].update(status='review', reason='Public parameters changed after reload.')
            if changes and not selected and checks[stage]['state_identical']:
                rounded = rounded_readback(info, reopened, changes)
                if rounded:
                    checks[stage]['rounded_readback'] = rounded
        elif not controls(info) and not checks[stage]['state_identical']:
            checks[stage].update(status='review', reason='State changed and no public parameters can be checked.')
        return original, state, after
    except (ValueError, OSError) as exc:
        checks[stage] = dict(status='failed', reason=str(exc)[:480])


def verify_audio(result, doc, job, window, clip, states):
    """Compare isolated renders from the selected state and the resaved slot."""
    checks = result['checks']
    original, state, after = states
    track, left, right, pre, tail = window
    job.update(start=(left-pre)/RATE, end=(right+tail)/RATE)
    mode = 'instrument' if result['mode'] == 'instrument' else 'dry'

    def render(slot):
        return audition(doc, job, track, mode, clip, slot, pre, right+tail-left)

    stage = 'audio'
    try:
        checks[stage], first, media = render(state)
        if checks[stage]['status'] != 'verified':
            return
        if mode == 'dry':
            # An effect may silently pass the original audio through. Hold every
            # other part of the signal path fixed, with no master or other inserts.
            dry_check, dry, version = render(None)
            need(version == media, 'Media changed during input comparison')
            difference = mcp_render.metrics(first, dry)
            del dry
            checks[stage]['dry_difference'] = difference
            if dry_check['metrics']['near_silent'] or difference['near_silent']:
                checks[stage].update(status='review', reason='No clear evidence of processing. Check input or preset.')
                return
        stage = 'reopened_audio'
        check, second, version = render(after)
        need(version == media, 'Media changed between renders')
        difference = mcp_render.metrics(second, first)
        if check['status'] == 'verified' and not difference['near_silent']:
            check.update(status='review', reason='Audio differs after reopening. Check random or time-based processing.')
        checks[stage] = dict(check, difference=difference)
        reload_check = checks['reload']
        if reload_check.get('rounded_readback') and check['status'] == 'verified' and difference['silent']:
            reload_check.update(status='verified', evidence='same_state_displays_and_audio')
            reload_check.pop('reason')
        preset_check = checks['preset']
        if preset_check['status'] == 'review':
            # Samplers can change kits without changing a single exposed parameter.
            # Compare the same input only for an otherwise inconclusive selection.
            stage = 'original_audio'
            del second
            baseline, audio, version = render(original)
            need(version == media, 'Media changed during preset comparison')
            checks[stage] = baseline
            delta = mcp_render.metrics(first, audio)
            preset_check['original_difference'] = delta
            if (preset_check['state_changed'] and not delta['near_silent'] and
                    baseline['status'] == check['status'] == checks['reload']['status'] == 'verified'):
                preset_check.update(status='verified', evidence='state_and_audio_changed')
                preset_check.pop('reason')
            else:
                preset_check['reason'] = 'The selected sound could not be distinguished reliably. Listen before choosing.'
        identity = result.get('phrase_sha256') or result['source_sha256']
        return first, (result['scope'], identity, track, clip, media, left, right, pre, tail)
    except MissingInput:
        kind = 'MIDI' if result['mode'] == 'instrument' else 'WAV'
        checks[stage] = dict(status='unverified', reason=f'Choose a track with local {kind} input for this probe.')
    except (ValueError, OSError) as exc:
        checks[stage] = dict(status='failed', reason=str(exc)[:480])


def probe(q, *, ram):
    need('destination' not in q, 'A probe never publishes a project or WAV')
    timeout = val(q.get('timeout_seconds', 90), 5, 300, True)
    changes = parameter_changes(q['changes']) if 'changes' in q else []
    checks = {k: dict(status='unverified') for k in
              ('load', 'read_parameters', 'write_parameters', 'preset', 'audio', 'reload', 'reopened_audio')}
    result = dict(scope='reaper_plugin_probe', live_host=False, checks=checks)
    with tempfile.TemporaryDirectory(prefix='qd-probe-') as temp:
        state = None
        if 'phrase' in q:
            options = {k:v for k,v in q.items() if k not in ('changes','preset','preset_id','preset_sha256')}
            options.setdefault('mode', 'instrument')
            source, identity, end = standalone(options, Path(temp), False, timeout)
            result.update(name=q['name'], phrase_sha256=identity)
            q = dict(q, track='track-1', end=end)
        else:
            need(not q.keys() & {'name','bpm'}, 'Select one existing slot by fx_id')
            source = local_rpp(q.get('source'))
        raw = read_project(source)
        doc = Document(raw)
        signature = sha(raw)
        if 'phrase' not in q:
            need(signature == q.get('source_sha256'), 'Project changed. Read the current RPP.')
            rid = q.get('fx_id')
            need(isinstance(rid, str) and rid in doc.fx, 'Select a current FX slot')
            row = doc.idx.rows[rid]
            need(row.values.get('bypass') == 0, 'Selected FX is bypassed')
            need(q.get('track', row.track) == row.track, 'FX belongs to another track')
            plain_slot(doc, rid, row.values['name'])
            state = slot_state(doc, rid)
            result.update(name=row.values['name'], source_sha256=signature, fx_id=rid)
            q = dict(q, track=row.track)
        instrument = result['name'].startswith(('VSTi: ', 'VST3i: '))
        result['mode'] = 'instrument' if instrument else 'track'
        need(q.get('mode', result['mode']) == result['mode'], 'Use the isolated mode for the selected plug-in')
        exe = reaper_render.executable()
        job = dict(action='render', trusted=True, source=str(source), source_sha256=signature, sample_rate=RATE,
                   render_delay=reaper_render.render_delay(q, timeout, instrument), timeout_seconds=timeout)
        window = select_range(doc, q)
        states = verify_slot(result, q, exe, timeout, state, changes)
        audio = verify_audio(result, doc, job, window, q.get('clip_id'), states) if states else None
        need(digest(source) == job['source_sha256'], 'Project changed during probe')
        if ram and audio:
            result.update(mcp_render.retain(*audio))
        return result
