"""REAPER extension rendering. Uses synthetic impulses. Only --host enables real rendering."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave
import uuid
from unittest.mock import patch

from check_reaper_patterns import fixture, impulse, sha
import reaper_render as rr
import product_edition

DEFAULT = '      WATCHER NONE TYPE 0 FOLLOW 0 LEVEL 0 HOLD 0 NOTIFY 1 1\n'
WATCH = '    <OSARA_PEAKWATCHER\n' + DEFAULT * 2 + '    >\n'
SNAPSHOT = '''    <SWSSNAPSHOT "Mix 1" 1 559 1700000000 ""
      <TRACK {00000000-0000-0000-0000-000000000000} 0.25 0 0 0 1 3 0 0 1 -1 1 -1 0 1 0
        NAME "" 0
        HWOUT 0 0 1 0 0 0 0 -1:U -1
      >
    >
'''
LABELS = '    <MIX_LABELS "标签"\n      <GROUP\n        COLOR 123\n      >\n    >\n'


def block(contents=''):
    return '  <EXTENSIONS\n' + contents + '  >\n'


def compare_paths(work, init, request):
    # No real extension DLL runs here. Only the process boundary is simulated.
    # Both WAVs go through the production decoder, comparison and publication.
    sample = work/'unknown-effect.rpp'
    state = block('    <MYSTERY_AUDIO\n      GAIN 0.25\n    >\n')
    raw = (init + state + '>\n').encode()
    sample.write_bytes(raw)
    scenarios = {
        'equal': ('identical', 'with_extensions'),
        'delta': ('different', 'with_extensions'),
        'no-baseline': ('unavailable', 'with_extensions'),
        'no-extension': ('unavailable', 'isolated'),
        'lost-record': ('unavailable', 'isolated'),
        'only-original': ('unavailable', 'unconfirmed'),
        'native-silent': ('unavailable', 'isolated'),
        'no-audio': (None, None),
    }
    for scenario, (status, selected) in scenarios.items():
        q = request(sample)
        out = work/(scenario+'.wav')
        q['destination'] = str(out)
        calls = []

        def host(exe, job, ini, timeout, *, reference=False):
            calls.append(reference)
            data = job.read_text(encoding='utf8')
            assert (state in data) == reference
            if (scenario=='no-audio' or scenario==('no-extension' if reference else 'no-baseline')
                    or (scenario=='only-original' and not reference)):
                raise ValueError('Synthetic host failure')
            if reference:
                proof = data.replace('GAIN 0.25','GAIN 1.0') if scenario in ('lost-record','only-original') else data
                (job.parent/'loaded.rpp').write_text(proof, encoding='utf8')
            level = 100 if reference and scenario != 'equal' else 200
            if scenario=='native-silent' and reference:
                level = 0
            with wave.open(str(job.parent/'mix.wav'), 'wb') as wav:
                wav.setparams((2,3,48000,0,'NONE','not compressed'))
                wav.writeframes(level.to_bytes(3,'little')*2*39600)

        with patch.object(rr,'executable',return_value=work/'reaper.exe'), \
             patch.object(rr,'prepare_extensions',return_value=True), patch.object(rr,'launch',host):
            c = rr.execute(q)
            assert c['ready'] and not calls and c['extension_block']=='native'
            try:
                r = rr.execute(dict(q,action='render',trusted=True,source_sha256=c['source_sha256'],compare_extensions=True))
            except ValueError:
                assert scenario=='no-audio' and not out.exists()
                continue
        assert status and r['extension_comparison']['status']==status, (scenario, r)
        assert r['extension_comparison']['selected']==selected
        assert r['extension_comparison']['records_confirmed']==(selected=='with_extensions')
        assert calls==[True,False] and sample.read_bytes()==raw
        assert r['verification']['sha256']==sha(out) and r['rendered']
        assert r.get('omitted_extensions',[]) == (['MYSTERY_AUDIO'] if selected=='isolated' else [])
        with wave.open(str(out),'rb') as wav:
            assert int.from_bytes(wav.readframes(1)[:3],'little')==(100 if scenario in ('delta','no-baseline','only-original') else 200)
        if status=='different':
            assert not r['verification']['comparison']['identical']
            assert r['verification']['comparison']['null_peak_dbfs'] is not None
    calls.clear()
    q['destination'] = str(work/'one-pass.wav')
    scenario = 'delta'
    with patch.object(rr,'executable',return_value=work/'reaper.exe'), \
         patch.object(rr,'prepare_extensions',return_value=True), patch.object(rr,'launch',host):
        r = rr.execute(dict(q,action='render',trusted=True,source_sha256=sha(sample)))
    assert calls == [True] and r['extension_comparison']['status']=='not_requested'
    assert r['extension_comparison']['selected']=='with_extensions'
    calls.clear()
    scenario = 'no-extension'
    out = work/'automatic.wav'
    with patch.object(rr,'executable',return_value=work/'reaper.exe'), \
         patch.object(rr,'prepare_extensions',return_value=True), patch.object(rr,'launch',host):
        r = rr.execute(dict(q,action='render',destination=str(out),trusted=True,source_sha256=sha(sample)))
    assert calls == [True,False] and r['extension_comparison']['status']=='not_requested'
    assert r['extension_comparison']['selected']=='isolated' and r['verification']['sha256']==sha(out)
    return list(scenarios)+['one-pass','automatic']


def run(args):
    work = Path(tempfile.mkdtemp(dir=args.output, prefix='rpp-ext-')).resolve()
    media = work/'input.wav'
    impulse(media)
    media_hash = sha(media)
    seed = work/'base.rpp'
    fixture(seed, media.name)
    source = seed.read_text(encoding='utf8')
    assert source.endswith('>\n')
    init = source[:-2]
    os.environ['QQ_DADDY_REAPER'] = str(args.host.resolve() if args.host else work/'not-installed/reaper.exe')
    os.environ.update(APPDATA=str(work), LOCALAPPDATA=str(work), QQ_DADDY_SETTINGS_DIR=str(work/'settings'))
    version = product_edition.current.version

    cli = [args.cli] if args.cli else [sys.executable, str(Path(rr.__file__).with_name('qq_ai_daddy.py'))]

    def call(q, via, refusal=None):
        if via == 'cli':
            p = subprocess.run([*cli, '--project-api', '-'], input=json.dumps(dict(q, op='reaper.render')).encode(),
                               capture_output=True, timeout=75)
            r = json.loads(p.stdout)
            assert bool(p.returncode) == bool(refusal), (p.returncode, r)
        else:
            request = [dict(id=1, method='initialize', params={'protocolVersion':'2025-06-18'}),
                       dict(method='notifications/initialized'),
                       dict(id=2, method='tools/call', params=dict(name='reaper_render', arguments=q))]
            data = b''.join((json.dumps(dict(row, jsonrpc='2.0'))+'\n').encode() for row in request)
            p = subprocess.run([*cli, '--daw-mcp'], input=data, capture_output=True, timeout=75, check=True)
            hello, reply = map(json.loads, p.stdout.splitlines())
            assert hello['result']['serverInfo']['version'] == version
            payload = reply['result']
            assert bool(payload.get('isError')) == bool(refusal), payload
            r = dict(error=payload['content'][0]['text']) if refusal else payload['structuredContent']
        if refusal:
            assert refusal in r['error'], (refusal, r)
        else:
            assert r['version'] == version and 'error' not in r, r
        return r

    def request(path):
        return dict(action='check', source=str(path), destination=str(path.with_suffix('.wav')),
                    start=.125, end=.95, sample_rate=48000, timeout_seconds=35)

    watch_id, snapshot_id = ('TEST_'+uuid.uuid4().hex for _ in range(2))
    valid = [
        ('ordinary', '', None, []),
        ('empty', block(), 'empty', []),
        ('whitespace', block('   \t\n\n'), 'empty', []),
        ('osara', block(WATCH), 'osara_peakwatcher_default', ['OSARA_PEAKWATCHER']),
        ('tabs', block('\n' + WATCH.replace(' NONE ', '\tNONE\t') + '  \n'), 'osara_peakwatcher_default',
         ['OSARA_PEAKWATCHER']),
        ('sws', block(SNAPSHOT + SNAPSHOT.replace('"Mix 1" 1', '"混音" 2')), 'omitted', ['SWSSNAPSHOT']),
        ('mixed', block(WATCH + SNAPSHOT), 'omitted', ['OSARA_PEAKWATCHER', 'SWSSNAPSHOT']),
        ('labels', block(LABELS + WATCH), 'omitted', ['MIX_LABELS', 'OSARA_PEAKWATCHER']),
        ('renamed', block(WATCH.replace('OSARA_PEAKWATCHER',watch_id) +
                          SNAPSHOT.replace('SWSSNAPSHOT',snapshot_id)), 'omitted', sorted([watch_id,snapshot_id])),
    ]
    summary = {}
    baseline = None
    plain_lines = rr.inspect_rpp(source.encode(), work)[0]
    for number, (name, extension, expected, omitted) in enumerate(valid):
        path = work/(name + '.rpp')
        project = (init + extension + '>\n' if name != 'tabs' else
                   source.replace('  <TRACK\n', extension + '  <TRACK\n'))
        raw = (project.replace('\n','\r\n') if number%2 else project).encode()
        path.write_bytes(raw)
        req = request(path)
        lines, _, _, _, info = rr.inspect_rpp(raw, work)
        assert info.get('extension_block') == expected
        job = work/name
        job.mkdir()
        copy = rr.make_copy(lines, job, .125, .95, 48000).read_text('utf8')
        if omitted:
            assert '<EXTENSIONS' not in copy and lines == plain_lines, name
        else:
            assert copy.count('<EXTENSIONS') == int(bool(extension)) and extension in copy
        assert 'old.wav' not in copy and '$track' not in copy
        assert 'RENDER_NORMALIZE' not in copy and 'RENDER_CFG2' not in copy
        assert 'RENDER_STEMS 0' in copy
        for via in ('cli','mcp'):
            check = call(req, via)
            assert check.get('extension_block') == expected and not check['rendered']
            assert check.get('omitted_extensions', []) == omitted
            assert all(any(tag in w for w in check['warnings']) for tag in omitted)
            assert check['expected_frames']==39600 and check['source_sha256']==sha(path)
            assert check['ready']==bool(args.host) and not Path(req['destination']).exists()
        summary[name] = expected
        if args.host:
            render = dict(req, action='render', trusted=True, source_sha256=sha(path))
            result = call(render, 'cli' if name in ('ordinary','empty','tabs') else 'mcp')
            assert result['rendered'] and result.get('extension_block') == expected
            assert result.get('omitted_extensions', []) == omitted
            out = Path(req['destination'])
            assert result['verification']['file_verified'] and result['verification']['sha256'] == sha(out)
            with wave.open(str(out), 'rb') as wav:
                assert (wav.getnframes(),wav.getnchannels(),wav.getsampwidth(),wav.getframerate())==(39600,2,3,48000)
                audio = wav.readframes(39600)
            if baseline is None:
                assert any(audio)
                baseline = audio
            assert audio == baseline
        assert path.read_bytes()==raw and sha(media)==media_hash

    # These names have no effect on the decision. Only the body changed.
    for name, contents in [
        ('unknown', '    <OTHER_EXTENSION\n      PARAM 0.2\n    >\n'),
        ('flat', '    CUSTOM&STATE 1 2\n    CUSTOM&STATE 1 2\n'),
        ('after', WATCH + '<OTHER_EXTENSION\n      PARAM 0.2\n    >\n'),
        ('old-name', '    <SWSSNAPSHOT\n      ROUTE 2\n    >\n'),
        ('active', WATCH.replace('NONE','TRACK MASTER',1)),
        ('value', WATCH.replace('HOLD 0','HOLD -1',1)),
        ('old-name2', '    <OSARA_PEAKWATCHER\n      GAIN 0.3\n    >\n'),
        ('snapshot-fx', SNAPSHOT.replace('NAME "" 0','<FXCHAIN\n>')),
        ('future', LABELS.replace('COLOR 123','COLOR 123\n        GAIN 0.1')),
    ]:
        p = work/(name+'.rpp')
        p.write_bytes((init+block(contents)+'>\n').encode())
        q = request(p)
        for via in ('cli','mcp'):
            c = call(q,via)
            assert c['extension_block']=='native' and c['ready']==bool(args.host)
            assert not c['rendered'] and not Path(q['destination']).exists()
    if args.host:
        # The test profile has no UserPlugins. A missing extension must not
        # prevent delivery of the checked isolated render.
        r = call(dict(q,action='render',trusted=True,source_sha256=sha(p),compare_extensions=True), 'cli')
        assert r['extension_comparison']['selected']=='isolated'
        assert r['extension_comparison']['status']=='unavailable'
        with wave.open(q['destination'],'rb') as wav:
            assert wav.readframes(39600)==baseline

    comparisons = compare_paths(work, init, request)
    refused = {
        'record': (block('    FILE "file.wav"\n'), 'EXTENSIONS'),
        'nested-queue': (block(LABELS.replace('COLOR 123','<RENDER_QUEUE\n>')), 'RENDER_QUEUE'),
        'nested-source': (block(LABELS.replace('COLOR 123','<SOURCE RPP_PROJECT\n>')), 'SOURCE'),
        'invalid-close': (block(LABELS.replace('COLOR 123','> malformed')), 'EXTENSIONS'),
        'nested-extensions': (block(LABELS.replace('COLOR 123',block())), 'EXTENSIONS'),
        'duplicate': (block()*2, 'EXTENSIONS'),
        'header': ('  <EXTENSIONS other\n  >\n', 'EXTENSIONS'),
        'nested': ('  <TRACK\n'+block()+'  >\n', 'EXTENSIONS'),
        'close': (block('   > invalid\n'), 'EXTENSIONS'),
        'truncated': ('  <EXTENSIONS\n', 'incomplete RPP'),
        'bare': (WATCH, 'OSARA_PEAKWATCHER'),
        'queue': (block()+'  <RENDER_QUEUE\n  >\n', 'RENDER_QUEUE'),
        'project-queue': ('  <REAPER_PROJECT_QUEUE\n  >\n'+block(WATCH), 'REAPER_PROJECT_QUEUE'),
        'bay': ('  <REAPER_PROJECT_BAY\n  >\n', 'REAPER_PROJECT_BAY'),
        'project': (block()+'  <SOURCE RPP_PROJECT\n  >\n', 'subproject'),
        'project-file': ('  <SOURCE WAVE\n    FILE "child.rpp"\n  >\n', 'subproject'),
    }
    for name, (extension, reason) in refused.items():
        bad = work/('reject-' + name + '.rpp')
        raw = (init + extension + '>\n').encode()
        bad.write_bytes(raw)
        q = request(bad)
        with patch.object(rr,'launch',side_effect=AssertionError('Unexpected host launch')):
            try:
                rr.execute(dict(q, action='render', trusted=True, source_sha256=sha(bad)))
            except ValueError as exc:
                assert reason in str(exc), (name, exc)
            else:
                raise AssertionError(name)
        if name in ('nested-queue','nested-source','queue','project'):
            for via in ('cli','mcp'):
                call(q,via,reason)
        assert bad.read_bytes()==raw and not Path(q['destination']).exists()

    # Changing settings after check must not authorize a different source.
    edited = work/'changed.rpp'
    edited.write_text(init+block()+'>\n',encoding='utf8')
    q = request(edited)
    check = call(q,'cli')
    edited.write_text(init+block(WATCH)+'>\n',encoding='utf8')
    with patch.object(rr,'launch',side_effect=AssertionError('Unexpected host launch')):
        try:
            rr.execute(dict(q,action='render',source_sha256=check['source_sha256'],trusted=True))
        except ValueError as exc:
            assert 'hash missing' in str(exc)
        else:
            raise AssertionError('Stale check accepted')
    assert not edited.with_suffix('.wav').exists()
    assert not list(work.glob('qd-reaper-*')) and not (work/'old.wav').exists()
    return dict(version=version, pass_cli_and_mcp=summary, comparisons=comparisons, rejected=list(refused),
                stale_hash_blocked=True, source_unchanged=True, render_copy_checked=True,
                real_host=bool(args.host), pcm_identical=True if args.host else None,
                frames_each=39600 if args.host else None)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--cli',type=Path,help='Packaged CLI (defaults to the source checkout)')
    p.add_argument('--host',type=Path,help='Explicit separate test REAPER executable')
    args=p.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    print(json.dumps(run(args)))
