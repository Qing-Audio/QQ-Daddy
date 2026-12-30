"""AI-facing REAPER preview regressions. Native tests use only disposable projects."""
import argparse
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

from check_reaper_arrangement import digest, mcp, midi

import mcp_render
import project_api


class Preview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='Preview 试听 ')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.src = self.root/'phrase.rpp'
        self.wav = self.root/'pulse.wav'
        with wave.open(str(self.wav), 'wb') as output:
            output.setparams((1, 2, 48000, 0, 'NONE', ''))
            output.writeframes((b'\x00\x10'*24 + b'\x00\xf0'*24)*3000)
        item = dict(type='wav', path=str(self.wav), length_seconds=3)
        tracks = [dict(name='Twin', items=[midi()]), dict(name='Twin', items=[item])]
        mcp('reaper_create', destination=str(self.src), bpm=120, tracks=tracks)
        self.original = digest(self.src)
        self.addCleanup(self.check_source)

    def check_source(self):
        self.assertEqual(digest(self.src), self.original)
        for key in list(mcp_render._store):
            mcp_render.discard(key)

    def request(self, operation, src=None, **kw):
        src = src or self.src
        return mcp('reaper_'+operation, source=str(src), source_sha256=digest(src), **kw)

    def rows(self, kind, src=None):
        return mcp('project_query', source=str(src or self.src), kind=kind)['items']

    def test_probe_without_host(self):
        request = dict(action='probe', name='VSTi: Synth (Example)', phrase=midi(), trusted=True)
        with patch.dict(os.environ, QQ_DADDY_REAPER=str(self.root/'missing'/'reaper.exe')):
            report = mcp('reaper_preview', **request)
            self.assertEqual(report, project_api.execute(dict(op='reaper.preview', **request)))
            self.assertEqual(report['checks']['load']['status'], 'failed')
            self.assertIn('REAPER', report['checks']['load']['reason'])
            for key in ('read_parameters', 'write_parameters', 'preset', 'audio', 'reload', 'reopened_audio'):
                self.assertEqual(report['checks'][key]['status'], 'unverified')
            self.assertNotIn('handle', report)
            for extra in ({'trusted':False}, {'destination':str(self.root/'new.wav')},
                          {'mode':'mix'}, {'fx_id':'track-1/fx0'}, {'phrase':{}}):
                with self.assertRaises(ValueError):
                    mcp('reaper_preview', **dict(request, **extra))
            self.assertFalse((self.root/'new.wav').exists())

    def test_probe_checks_rounded_readback(self):
        import numpy as np
        request = dict(action='probe', trusted=True, name='VST3i: Keys (Example)', phrase=midi(),
                       changes=[dict(index=0, name='Gain', expect=.5, value=.25)])
        def info(gain, other, display='31 Hz', ident='1:freq'):
            return dict(name=request['name'], identifier='example', reaper='7.test', parameters=[
                dict(index=0, name='Gain', ident='0:gain', normalized=gain, display='-9 dB'),
                dict(index=1, name='Freq', ident=ident, normalized=other, display=display)])
        def check(*, gain=.25, other=.09488756, display='31 Hz', ident='1:freq',
                  state=b'same', audio=.2, status='verified'):
            reads = [(info(.5, .095), None), (info(.25, .095), None), (info(gain, other, display, ident), None)]
            wavs = [(dict(status='verified'), np.array([.2]), 'input'),
                    (dict(status=status), np.array([audio]), 'input')]
            with patch('reaper_render.executable', return_value=Path('reaper')), \
                 patch('reaper_probe.slot_job', side_effect=reads), \
                 patch('reaper_probe.slot_state', side_effect=[b'initial',b'same',state]), \
                 patch('reaper_probe.audition', side_effect=wavs) as render:
                report = mcp('reaper_preview', **request)
            self.assertEqual(render.call_count, 2)
            if 'handle' in report:
                mcp('release_render', handle=report['handle'])
            return report['checks']['reload']
        passed = check()
        self.assertEqual(passed['status'], 'verified')
        self.assertEqual(passed['rounded_readback']['count'], 1)
        self.assertEqual(passed['rounded_readback']['sample'][0]['display'], '31 Hz')
        for bad in (dict(gain=.2499), dict(other=.12), dict(display='32 Hz'), dict(display=''),
                    dict(ident='1:other'), dict(state=b'different'), dict(audio=.200001), dict(status='review')):
            with self.subTest(bad=bad):
                self.assertEqual(check(**bad)['status'], 'review')

    def test_native_probe_phrase(self):
        if not config.host:
            self.skipTest('pass --host for a REAPER instrument probe')
        request = dict(action='probe', name='VSTi: ReaSynth (Cockos)', phrase=midi(), trusted=True,
                       render_delay=0, changes=[dict(index=0, name='Attack', expect=.0006, value=.1)])
        report = mcp('reaper_preview', **request)
        checks = report['checks']
        for key in ('load', 'read_parameters', 'write_parameters', 'reload', 'audio', 'reopened_audio'):
            self.assertEqual(checks[key]['status'], 'verified', (key, checks[key]))
        self.assertGreater(checks['read_parameters']['count'], 0)
        self.assertEqual(checks['read_parameters']['sample'][0]['name'], 'Attack')
        self.assertLessEqual(len(checks['read_parameters']['sample']), 8)
        self.assertEqual(checks['preset']['status'], 'unverified')
        self.assertTrue(mcp('release_render', handle=report['handle'])['released'])
        self.assertEqual(mcp('render_status')['count'], 0)

    def test_probe_saved_slot_guards(self):
        from reaper_presets import chain
        slot = chain(b'<JS test/gain.jsfx ""\n  1 - -\n>\n')
        source = self.root/'fx.rpp'
        source.write_bytes(self.src.read_bytes().replace(b'    <ITEM', b'    <FXCHAIN\n'+slot+b'    >\n    <ITEM'))
        request = dict(action='probe', fx_id='track-2/fx0', trusted=True, source=str(source),
                       source_sha256=digest(source))
        with patch.dict(os.environ, QQ_DADDY_REAPER=str(self.root/'missing'/'reaper.exe')):
            result = mcp('reaper_preview', **request)
            self.assertEqual(result['name'], 'test/gain.jsfx')
            self.assertEqual(result['checks']['load']['status'], 'failed')
            for extra in ({'track':'track-1'}, {'source_sha256':'0'*64}, {'mode':'instrument'}, {'mode':'mix'},
                          {'fx_id':'track-2/fx9'}, {'name':'other'}, {'preset':'bank.rpl'}, {'end':31},
                          {'preset_id':'wrong', 'preset':'file', 'preset_sha256':'0'*64}):
                with self.assertRaises(ValueError, msg=str(extra)):
                    mcp('reaper_preview', **dict(request, **extra))
            source.write_bytes(source.read_bytes().replace(b'BYPASS 0 0', b'BYPASS 1 0'))
            with self.assertRaisesRegex(ValueError, 'bypass'):
                mcp('reaper_preview', **dict(request, source_sha256=digest(source)))

    def test_native_probe_effect(self):
        if not config.host:
            self.skipTest('pass --host to check for unprocessed audio')
        from reaper_presets import chain
        folder = self.root/'Effects'
        folder.mkdir()
        (folder/'gain.jsfx').write_text('desc:Test Gain\nslider1:1<0,1,0.01>Gain\n'
                                        '@sample\nspl0*=slider1; spl1*=slider1;\n', encoding='utf8')
        source = self.root/'gain.rpp'
        slot = chain(b'<JS gain.jsfx ""\n  1 - -\n>\n')
        source.write_bytes(self.src.read_bytes().replace(b'    <ITEM', b'    <FXCHAIN\n'+slot+b'    >\n    <ITEM'))
        before = digest(source)
        opts = dict(action='probe', trusted=True, fx_id='track-2/fx0', end=.5)
        with patch('reaper_render.profile_for', return_value=self.root), \
             patch('reaper_fx.profile_for', return_value=self.root):
            result = self.request('preview', source, **opts)
            check = result['checks']['audio']
            self.assertEqual(check['status'], 'review', check)
            self.assertTrue(check['dry_difference']['silent'])
            self.assertNotIn('handle', result)
            changed = self.request('preview', source, **opts,
                                   changes=[dict(index=0, name='Gain', expect=1, value=.25)])
            self.assertEqual(changed['checks']['audio']['status'], 'verified', changed)
            self.assertAlmostEqual(changed['checks']['audio']['metrics']['rms_dbfs'], -30.103, places=1)
            self.assertEqual(changed['checks']['reopened_audio']['status'], 'verified')
            self.assertTrue(mcp('release_render', handle=changed['handle'])['released'])
        self.assertEqual(digest(source), before)

    def test_native_probe_wrong_preset(self):
        if not config.host:
            self.skipTest('pass --host to check a rejected preset')
        bank = self.root/'wrong.RfxChain'
        bank.write_bytes(b'BYPASS 0 0 0\n<JS other ""\n  1 -\n>\nWAK 0 0\n')
        request = dict(action='probe', name='VSTi: ReaSynth (Cockos)', phrase=midi(), trusted=True,
                       render_delay=0, preset=str(bank), preset_sha256=digest(bank))
        result = mcp('reaper_preview', **request)
        checks = result['checks']
        self.assertEqual(checks['load']['status'], 'verified')
        self.assertEqual(checks['read_parameters']['status'], 'verified')
        self.assertEqual(checks['preset']['status'], 'failed')
        self.assertIn('another plug-in', checks['preset']['reason'])
        self.assertEqual(checks['audio']['status'], 'unverified')
        self.assertNotIn('handle', result)
        self.assertEqual(mcp('render_status')['count'], 0)

    def test_native_probe_independent_checks(self):
        if not config.host:
            self.skipTest('pass --host to probe a REAPER preset')
        import reaper_render
        library = reaper_render.executable().parent/'Plugins/FX/reaeq.dll.rpl'
        if not library.is_file():
            self.skipTest('Requires the bundled ReaEQ library')
        name = 'VST: ReaEQ (Cockos)'
        bank = mcp('reaper_fx', action='presets', name=name, preset=str(library), trusted=True)
        chosen = next(p for p in bank['presets'] if 'Cymbals' in p['name'])
        base = self.root/'eq.rpp'
        self.request('fx', action='add', name=name, track='track-2', trusted=True, destination=str(base))
        before = digest(base)
        result = project_api.execute(dict(op='reaper.preview', source=str(base), source_sha256=before,
            action='probe', trusted=True, fx_id='track-2/fx0', end=.5, preset_id=chosen['preset_id'],
            changes=[dict(index=0, name='Stale control', expect=.5, value=.2)]))
        checks = result['checks']
        self.assertEqual(checks['write_parameters']['status'], 'failed')
        self.assertEqual(checks['preset'].get('name'), chosen['name'], checks)
        for key in ('load', 'read_parameters', 'preset', 'audio', 'reload', 'reopened_audio'):
            self.assertEqual(checks[key]['status'], 'verified', (key, checks[key]))
        self.assertEqual(result['audio_target'], 'preset')
        self.assertNotIn('handle', result)
        self.assertEqual(digest(base), before)
        self.assertEqual(list(self.root.glob('*.wav')), [self.wav])

    def test_native_probe_no_input(self):
        if not config.host:
            self.skipTest('pass --host to separate missing input and silent output')
        from reaper_presets import chain
        folder = self.root/'Effects'
        folder.mkdir()
        (folder/'mute.jsfx').write_text('desc:Test Mute\n@sample\nspl0=0; spl1=0;\n', encoding='utf8')
        source = self.root/'silent.rpp'
        slot = chain(b'<JS mute.jsfx ""\n  - - -\n>\n')
        source.write_bytes(self.src.read_bytes().replace(b'    <ITEM', b'    <FXCHAIN\n'+slot+b'    >\n    <ITEM'))
        opts = dict(action='probe', trusted=True, end=.5)
        with patch('reaper_render.profile_for', return_value=self.root), \
             patch('reaper_fx.profile_for', return_value=self.root):
            missing = self.request('preview', source, fx_id='track-1/fx0', **opts)
            self.assertEqual(missing['checks']['audio']['status'], 'unverified')
            self.assertIn('WAV', missing['checks']['audio']['reason'])
            silent = self.request('preview', source, fx_id='track-2/fx0', **opts)
            self.assertEqual(silent['checks']['read_parameters']['status'], 'not_exposed')
            self.assertEqual(silent['checks']['audio']['status'], 'review')
            self.assertTrue(silent['checks']['audio']['metrics']['silent'])
            self.assertNotIn('handle', silent)

    def test_location(self):
        points = [dict(bar=1, beat=1), dict(bar=2, beat=2.5), dict(bar=4)]
        data = self.request('locate', positions=points)
        self.assertEqual(data['seconds'], [0, 2.75, 6])
        self.assertEqual(data['source_sha256'], self.original)
        for bad in ([dict(bar=0)], [dict(bar=1, beat=5)], [dict(bar=True)], []):
            with self.assertRaises(ValueError):
                self.request('locate', positions=bad)
        variable = self.root/'changes.rpp'
        variable.write_bytes(self.src.read_bytes().replace(
            b'  <TRACK', b'  <TEMPOENVEX\n    PT 0 120 1\n    PT 3 100 1\n  >\n  <TRACK', 1))
        with self.assertRaises(ValueError):
            self.request('locate', variable, positions=points)

    def test_identity_through_reorder_and_copy(self):
        ids = [self.rows(k)[0]['values']['guid'] for k in ('track', 'clip')]
        moved = self.root/'reordered.rpp'
        self.request('tracks', action='layout', tracks=[dict(track='track-2'), dict(track='track-1')],
                     destination=str(moved))
        track, item = self.request('locate', moved, guids=ids)['targets']
        self.assertEqual((track['track'], item['track']), ('track-2', 'track-2'))
        copied = self.root/'copy.rpp'
        self.request('clips', moved, edits=[dict(action='copy', clip_id=item['id'], track='track-1',
                                                  position_seconds=4)], destination=str(copied))
        items = self.rows('clip', copied)
        self.assertEqual(len({row['values']['guid'] for row in items}), 3)
        self.assertEqual(self.request('locate', copied, guids=ids)['targets'][1]['id'], items[-1]['id'])
        dup = self.root/'ambiguous.rpp'
        dup.write_bytes(copied.read_bytes().replace(items[1]['values']['guid'].encode(), ids[1].encode()))
        with self.assertRaises(ValueError):
            self.request('locate', dup, guids=ids)

    @patch('reaper_render.executable', return_value=Path('reaper'))
    def test_preview_scopes(self, _host):
        clip = self.rows('clip')[1]['id']
        for mode in ('dry', 'track', 'bus', 'mix'):
            data = self.request('preview', action='check', mode=mode, clip_id=clip, tail=.25)
            self.assertEqual((data['start'], data['end'], data['track']), (0, 3.25, 'track-2'))
            self.assertTrue(data['ready'])
            self.assertFalse(data['rendered'])
        data = self.request('preview', mode='mix', bars=[dict(bar=1, beat=3), dict(bar=2)])
        self.assertEqual((data['start'], data['end'], data['preroll']), (1, 2, 1))
        marked = self.root/'marked.rpp'
        self.request('markers', edits=[dict(action='add', kind='region', name='副歌',
                                            position_seconds=.25, end_seconds=1.25)], destination=str(marked))
        region = self.rows('region', marked)[0]['id']
        data = self.request('preview', marked, mode='track', track='track-2', region_id=region)
        self.assertEqual((data['start'], data['end']), (.25, 1.25))

    def test_instrument_excludes_same_track_audio(self):
        from reaper_presets import chain
        from reaper_project import compose
        item = dict(type='wav', path=str(self.wav), length_seconds=1)
        raw, _, _ = compose([dict(name='Mixed', items=[midi(), item])], 120)
        stub = b'<VST "VSTi: Test (Example)" example.dll 0 "" 123 ""\n>\n'
        mixed = self.root/'mixed.rpp'
        mixed.write_bytes(raw.replace(b'    <ITEM', b'    <FXCHAIN\n'+chain(stub)+b'    >\n    <ITEM', 1))
        instrument = self.request('preview', mixed, mode='instrument', track='track-1')
        self.assertEqual(instrument['media_count'], 0)
        self.assertEqual(instrument['render_delay'], 5)
        self.assertEqual(instrument['midi']['unmuted_source_notes'], 1)
        dry = self.request('preview', mixed, mode='dry', track='track-1')
        self.assertEqual(dry['media_count'], 1)
        self.assertEqual(dry['render_delay'], 0)
        self.assertNotIn('midi', dry)
        self.assertEqual(self.request('preview', mixed, mode='track', track='track-1')['media_count'], 1)
        audio = self.rows('clip', mixed)[1]
        with self.assertRaisesRegex(ValueError, 'MIDI'):
            self.request('preview', mixed, mode='instrument', clip_id=audio['id'])

    def test_render_delay(self):
        import reaper_render
        delayed = self.root/'instrument.rpp'
        raw = self.src.read_bytes().replace(b'  <TRACK', b'  RENDER_STEMS 2\n  RENDER_QDELAY 55\n  <TRACK', 1)
        slot = b'    <FXCHAIN\n      <VST "VST3i: Kit (Example)" kit.vst3 0 "" 123 ""\n      >\n    >\n'
        delayed.write_bytes(raw.replace(b'    <ITEM', slot+b'    <ITEM', 1))
        args = dict(action='check', destination=str(self.root/'out.wav'))
        self.assertEqual(self.request('render', delayed, **args)['render_delay'], 5)
        self.assertEqual(self.request('render', delayed, render_delay=0, **args)['render_delay'], 0)
        self.assertEqual(self.request('render', self.src, **args)['render_delay'], 0)
        plan = mcp('reaper_preview', mode='instrument', name='VST3i: Kit (Example)', phrase=midi())
        self.assertEqual(plan['render_delay'], 5)
        self.assertEqual(self.request('preview', delayed, render_delay=12)['render_delay'], 12)
        for n in (True, -1, 61, 1.5, 30):
            with self.assertRaises(ValueError):
                self.request('preview', delayed, render_delay=n, timeout_seconds=30)
        rows, *_ = reaper_render.inspect_rpp(delayed.read_bytes(), self.root)
        job = reaper_render.make_copy(rows, self.root, 0, 1, 48000, render_delay=7)
        copy = job.read_text(encoding='utf8')
        self.assertEqual(copy.count('RENDER_QDELAY'), 1)
        self.assertIn('RENDER_QDELAY 7\n', copy)
        self.assertEqual(copy.count('RENDER_STEMS'), 1)
        self.assertIn('RENDER_STEMS 1048576\n', copy)

    def test_faint_instrument_preview(self):
        from reaper_preview import finish
        with wave.open(str(self.wav), 'wb') as output:
            output.setparams((2, 2, 48000, 0, 'NONE', ''))
            output.writeframes(b'\x01\x00\xff\xff'*48000)
        result = dict(source_sha256=self.original, mode='instrument', frames=48000, warnings=[])
        clip = finish(result, self.wav, None, True, ('test',), 0, self.src)
        self.assertFalse(clip['usable'])
        self.assertFalse(clip['metrics']['silent'])
        self.assertTrue(clip['delivered'])
        self.assertTrue(any('sample' in w for w in clip['warnings']))

    def test_preview_guards(self):
        clip = self.rows('clip')[1]['id']
        for args in [dict(mode='track'), dict(track='track-8'), dict(start=-1), dict(tail=90),
                     dict(mode='dry', track='track-1'), dict(clip_id=clip, track='track-1'),
                     dict(mode='instrument', track='track-2'), dict(end=32), dict(start=1, clip_id=clip),
                     dict(bars=[dict(bar=1)]), dict(action='render'), dict(action='render', trusted='yes')]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.request('preview', **args)
        with self.assertRaises(ValueError):
            mcp('reaper_preview', source=str(self.src), source_sha256='0'*64, mode='mix')

    def routed_project(self):
        from reaper_project import compose
        audio = dict(type='wav', path=str(self.wav), length_seconds=2)
        raw, doc, _ = compose([dict(name='Send', items=[audio]), dict(name='Return')], 120)
        pos = doc.track_ids['track-2'].end
        path = self.root/'routed.rpp'
        path.write_bytes(doc.patch([(pos, pos, b"    AUXRECV 0 0 0.5 0 0 0 0 0 0 -1:U 0 -1 ''\n")]))
        return path

    def test_return_without_local_items(self):
        import reaper_render
        project = self.routed_project()
        direct = self.request('preview', project, mode='track', track='track-2', end=1)
        self.assertEqual(direct['media_count'], 0)
        self.assertTrue(any('bus' in w and 'no local items' in w for w in direct['warnings']))
        bus = self.request('preview', project, mode='bus', track='track-2', end=1)
        self.assertEqual(bus['media_count'], 1)
        empty = b'<REAPER_PROJECT 0.1\n  <TRACK\n  >\n>\n'
        with self.assertRaises(ValueError):
            reaper_render.inspect_rpp(empty, self.root)

    def test_native_track(self):
        if not config.host:
            self.skipTest('pass --host for native render tests')
        args = dict(action='render', mode='track', track='track-2', start=.5, end=1.5, trusted=True)
        data = self.request('preview', **args)
        self.assertEqual(data['frames'], 48000)
        self.assertAlmostEqual(data['metrics']['rms_dbfs'], -18.0618, places=2)
        self.assertFalse(data['live_host'])
        self.assertTrue(mcp('release_render', handle=data['handle'])['released'])
        dest = self.root/'excerpt.wav'
        result = project_api.execute(dict(op='reaper.preview', source=str(self.src), source_sha256=self.original,
                                          destination=str(dest), **args))
        self.assertNotIn('handle', result)
        with wave.open(str(dest)) as f:
            self.assertEqual((f.getnchannels(), f.getframerate(), f.getsampwidth(), f.getnframes()),
                             (2, 48000, 3, 48000))
        before = digest(dest)
        with self.assertRaises(ValueError):
            self.request('preview', destination=str(dest), **args)
        self.assertEqual(digest(dest), before)

    def test_native_routing(self):
        if not config.host:
            self.skipTest('pass --host to measure routing')
        project = self.root/'routing.rpp'
        audio = dict(type='wav', path=str(self.wav), length_seconds=2)
        self.request('tracks', action='layout', tracks=[
            dict(track='track-1'), dict(name='Folder', volume=.5), dict(track='track-2', depth=1),
            dict(name='Other', items=[audio])], destination=str(project))
        args = dict(track='track-3', action='render', trusted=True, end=1)
        levels = {}
        for mode in ('track', 'bus', 'mix'):
            info = self.request('preview', project, mode=mode, **args)
            levels[mode] = info['metrics']['rms_dbfs']
            mcp('release_render', handle=info['handle'])
        self.assertAlmostEqual(levels['bus'] - levels['track'], -6.0206, places=2)
        self.assertAlmostEqual(levels['mix'] - levels['track'], 3.5218, places=2)
        mute = self.request('preview', project, mode='track', track='track-1', action='render',
                            trusted=True, end=1, destination=str(self.root/'silent.wav'))
        self.assertTrue(mute['metrics']['silent'])
        self.assertFalse(mute['delivered'])
        self.assertNotIn('handle', mute)
        self.assertFalse((self.root/'silent.wav').exists())
        routed = self.routed_project()
        args = dict(action='render', trusted=True, track='track-2', end=1)
        direct = self.request('preview', routed, mode='track', **args)
        self.assertTrue(direct['metrics']['silent'])
        self.assertFalse(direct['delivered'])
        bus = self.request('preview', routed, mode='bus', **args)
        self.assertAlmostEqual(bus['metrics']['rms_dbfs'], -24.0824, places=2)

    def test_listen_matched(self):
        import numpy as np
        wave = np.repeat((.2 * np.sin(np.arange(48000) * np.pi / 24))[:, None], 2, axis=1).astype('float32')
        pair = [mcp_render.retain(wave * gain, ('reference',))['handle'] for gain in (1, .5)]
        before, after = pair
        a = mcp('listen_render', handle=before, match_to=after, seconds=.1)
        b = mcp('listen_render', handle=after, match_to=before, seconds=.1)
        self.assertAlmostEqual(a['rms_dbfs'], b['rms_dbfs'], places=2)
        self.assertAlmostEqual(a['match_gain_db'], -6.0206, places=2)
        self.assertEqual(b['match_gain_db'], 0)
        delta = mcp('compare_renders', before=before, after=after)
        self.assertAlmostEqual(delta['rms_delta_db'], -6.0206, places=2)
        other = mcp_render.retain(wave, ('other',))['handle']
        with self.assertRaises(ValueError):
            mcp('listen_render', handle=before, match_to=other)
        mcp('release_render', handle=other)
        self.assertTrue(np.all(wave == 0))

    def test_native_phrase_and_preset(self):
        if not config.host:
            self.skipTest('pass --host to test REAPER sound selection')
        name = 'VSTi: ReaSynth (Cockos)'
        phrase = midi()
        phrase.pop('position_seconds')
        args = dict(name=name, phrase=phrase, mode='instrument', action='render', trusted=True)
        a = mcp('reaper_preview', **args)
        self.assertFalse(a['metrics']['silent'])
        self.assertEqual(a['frames'], 48000)
        synth = self.root/'synth.rpp'
        self.request('fx', action='add', name=name, track='track-1', trusted=True, destination=str(synth))
        slot = dict(trusted=True, fx_id='track-1/fx0')
        params = self.request('fx', synth, action='parameters', search='Attack', **slot)
        attack = params['parameters'][0]
        change = dict(index=attack['index'], name=attack['name'], expect=attack['normalized'], value=.5)
        b = mcp('reaper_preview', changes=[change], **args)
        self.assertLess(mcp('compare_renders', before=a['handle'], after=b['handle'])['rms_delta_db'], -3)
        altered = self.root/'changed.rpp'
        self.request('fx', synth, action='set', changes=[change], destination=str(altered), **slot)
        bank = self.root/'缓起.RfxChain'
        saved = self.request('fx', altered, action='save_preset', destination=str(bank), **slot)
        self.assertEqual(saved['result']['destination_sha256'], digest(bank))
        preset = dict(preset=str(bank), preset_sha256=digest(bank))
        rebuilt = self.root/'restored.rpp'
        result = self.request('fx', synth, action='load_preset', destination=str(rebuilt), **slot, **preset)
        self.assertTrue(result['result']['isolated_slot_reloaded'])
        reloaded = self.request('fx', rebuilt, action='parameters', search='Attack', **slot)
        self.assertAlmostEqual(reloaded['parameters'][0]['normalized'], .5, places=5)
        c = mcp('reaper_preview', **preset, **args)
        self.assertAlmostEqual(mcp('compare_renders', before=c['handle'], after=b['handle'])['rms_delta_db'],
                               0, places=2)
        d = self.request('preview', synth, track='track-1', mode='instrument', action='render',
                         clip_id=self.rows('clip', synth)[0]['id'], trusted=True)
        self.assertFalse(d['metrics']['silent'])
        self.assertEqual(len(list(self.root.glob('*.rpp'))), 4)
        for sample in (a, b, c):
            mcp('release_render', handle=sample['handle'])
        mixed = self.root/'mixed.rpp'
        self.request('clips', synth, edits=[dict(action='copy', track='track-1', position_seconds=0,
                                                clip_id=self.rows('clip', synth)[1]['id'])], destination=str(mixed))
        args = dict(action='render', trusted=True, track='track-1', start=.25, end=1.25)
        solo = self.request('preview', mixed, mode='instrument', **args)
        self.assertEqual(solo['media_count'], 0)
        import numpy as np
        np.testing.assert_array_equal(mcp_render.lookup(d['handle'])['pcm'], mcp_render.lookup(solo['handle'])['pcm'])
        dry = self.request('preview', mixed, mode='dry', **args)
        self.assertAlmostEqual(dry['metrics']['rms_dbfs'], -18.0618, places=2)

    def test_phrase_guards(self):
        phrase = midi()
        name = 'VSTi: ReaSynth (Cockos)'
        plan = mcp('reaper_preview', name=name, phrase=phrase, mode='instrument')
        self.assertEqual((plan['frames'], plan['rendered']), (48000, False))
        for overrides in (dict(name='VST: ReaEQ (Cockos)'), dict(phrase=dict(type='wav')),
                          dict(end=2), dict(action='render'), dict(track='track-2')):
            with self.assertRaises(ValueError):
                mcp('reaper_preview', **dict(dict(name=name, mode='instrument', phrase=phrase), **overrides))

    def test_catalog(self):
        import reaper_fx
        data = dict(reaper='7.test', plugins=[
            dict(name='VST3i: Warm Keys (Example)', identifier='piano.vst3'),
            dict(name='VST: Plate (Another)', identifier='verb.dll')])
        exe = self.root/'reaper.exe'
        exe.touch()
        (self.root/'reaper.ini').touch()
        with patch.object(reaper_fx, 'executable', return_value=exe), \
             patch.object(reaper_fx, 'slot_job', return_value=(data, None)) as job:
            args = dict(action='catalog', trusted=True, role='instrument')
            found = mcp('reaper_fx', search='warm', vendor='example', **args)
            self.assertEqual(found['plugins'][0]['role'], 'instrument')
            self.assertEqual(found['plugins'][0]['vendor'], 'Example')
            self.assertEqual(found['matched'], 1)
            self.assertEqual(mcp('reaper_fx', role='effect', action='catalog', trusted=True)['matched'], 1)
            self.assertEqual(job.call_count, 1)
            (self.root/'reaper-vstplugins64.ini').write_bytes(b'changed')
            mcp('reaper_fx', **args)
            self.assertEqual(job.call_count, 2)
            (self.root/'reaper-vstshells64.ini').write_bytes(b'changed')
            mcp('reaper_fx', **args)
            self.assertEqual(job.call_count, 3)
            mcp('reaper_fx', refresh=True, **args)
            self.assertEqual(job.call_count, 4)

    def test_shell_profile_and_scan(self):
        from instrument_catalog import _reaper_classes
        from reaper_render import prepare_profile
        exe = self.root/'reaper.exe'
        (self.root/'reaper.ini').touch()
        module = self.root/'Pack 1.2.vst3'
        module.touch()
        cache = 'reaper-vstshells64.ini'
        (self.root/cache).write_bytes(b'[Pack_1.2.vst3]\ncount=2\n')
        ini = self.root/'reaper-vstplugins64.ini'
        ini.write_text('[vstcache]\nPack_1.2.vst3=ABCD,0,<SHELL>\n'
                       'Pack_1.2.vst3<75=ABCD,75{'+'A'*32+',Hall (Example)\n'
                       'Pack_1.2.vst3<80=ABCD,80{'+'B'*32+',Keys (Example)!!!VSTi\n'
                       'Pack_1.2.vst3<91=ABCD,92{'+'C'*32+',Wrong (Example)\n')
        with patch('reaper_render.executable', return_value=exe):
            self.assertEqual([(cid, name, inst) for _,cid,name,_,inst,_ in _reaper_classes([module])],
                             [('A'*32, 'Hall', False), ('B'*32, 'Keys', True)])
        for enabled in (True, False):
            copy = prepare_profile(self.root/str(enabled), exe, enabled, 48000).parent/cache
            self.assertEqual(copy.exists(), enabled)
            if enabled:
                self.assertEqual(copy.read_bytes(), (self.root/cache).read_bytes())

    def test_shell_presets_are_per_component(self):
        from reaper_preset_library import query, resolve
        from instrument_catalog import decode
        exe = self.root/'reaper.exe'
        (self.root/'reaper.ini').touch()
        cfg = self.root/'presets'
        cfg.mkdir()
        (cfg/'vst3-Pack 1-75.ini').write_text(
            '[General]\nNbPresets=1\n[Preset0]\nName=Bright\nLen=5\nData=6162636462EC\n')
        module = str(self.root/'Pack 1.2.vst3')
        name = 'VST3: Hall (Example)'
        hit = query(exe, name, module+'<75')
        self.assertEqual(hit['file_name'], 'vst3-Pack 1-75.ini')
        with patch('reaper_fx.executable', return_value=exe):
            _, preset = resolve(decode(hit['presets'][0]['preset_id']), name)
        self.assertEqual(preset.data, b'abcdb')
        self.assertEqual(query(exe, 'VST3: Plate (Example)', module+'<80')['origin'], 'none')
        for suffix in ('<', '<-1', '<1<2', '<9.ini', '<75:bad'):
            with self.assertRaises(ValueError):
                query(exe, name, module+suffix)

    def test_render_shell_detection(self):
        from reaper_render import uses_shell
        header = '  <VST "VST3: Hall" "Pack.vst3" 0 "" 75{'+'A'*32+'} ""'
        self.assertFalse(uses_shell(self.root, [header]))
        cache = self.root/'reaper-vstshells64.ini'
        cache.write_text('[Pack.vst3]\ncount=1\npl0=75{'+'a'*32+'\n')
        self.assertTrue(uses_shell(self.root, [header]))
        for line in (header.replace('75{','76{'), header.replace('AA','BB'), header.replace('<VST','NOTES')):
            self.assertFalse(uses_shell(self.root, [line]))
        # A shell and JSFX share a single private job and profile.
        exe = self.root/'reaper.exe'
        (self.root/'reaper.ini').touch()
        script = self.root/'Effects'/'gain.jsfx'
        script.parent.mkdir()
        script.write_text('desc:Gain\n@sample\nspl0 *= .5;\n')
        fx = b'    <FXCHAIN\n'+header.encode()+b'\n>\n<JS gain.jsfx ""\n>\n>\n'
        mixed = self.root/'mixed.rpp'
        mixed.write_bytes(self.src.read_bytes().replace(b'    <ITEM', fx+b'    <ITEM', 1))
        def launch(exe, job, ini, timeout, *, reference, shell):
            self.assertTrue(shell and not reference)
            self.assertEqual(ini.parent.parent, job.parent)
            self.assertEqual((ini.parent/'Effects/gain.jsfx').read_bytes(), script.read_bytes())
            raise ValueError('Test stopped before host launch')
        with patch('reaper_render.executable', return_value=exe), patch('reaper_render.launch', launch), \
             self.assertRaisesRegex(ValueError, 'Test stopped before host launch'):
            self.request('render', mixed, action='render', trusted=True, start=0, end=1,
                         destination=str(self.root/'unused.wav'))

    def test_preset_guards(self):
        from plugin_state import make_preset
        from reaper_presets import chain
        stub = b'<VST "VSTi: Test (Example)" example.dll 0 "" 123 ""\n>\n'
        project = self.root/'instrument.rpp'
        project.write_bytes(self.src.read_bytes().replace(
            b'    <ITEM', b'    <FXCHAIN\n'+chain(stub)+b'    >\n    <ITEM', 1))
        preset = self.root/'test.RfxChain'
        args = dict(fx_id='track-1/fx0', trusted=True)
        self.request('fx', project, action='save_preset', destination=str(preset), **args)
        before = digest(preset)
        with self.assertRaises(ValueError):
            self.request('fx', project, action='save_preset', destination=str(preset), **args)
        self.assertEqual(before, digest(preset))
        result = self.root/'reject.rpp'
        with patch('reaper_fx.slot_job') as start:
            for candidate in (chain(stub)+chain(stub), chain(stub.replace(b'example.dll',b'other.dll')),
                              chain(stub)+b'LASTSEL 0\n', b'<VST\n', b''):
                preset.write_bytes(candidate)
                with self.assertRaises(ValueError):
                    self.request('fx', project, action='load_preset', preset=str(preset),
                                 preset_sha256=digest(preset), destination=str(result), **args)
            preset = self.root/'mismatch.vstpreset'
            preset.write_bytes(make_preset('2'*32, {b'Comp':b'opaque'}))
            with self.assertRaises(ValueError):
                self.request('fx', project, action='load_preset', preset=str(preset),
                             preset_sha256=digest(preset), destination=str(result), **args)
            with self.assertRaises(ValueError):
                self.request('preview', project, mode='instrument', track='track-1', preset=str(preset),
                             preset_sha256='f'*64, action='render', **args)
            start.assert_not_called()
        self.assertFalse(result.exists())

    def test_preview_cleanup(self):
        import subprocess
        args = dict(mode='track', track='track-2', action='render', trusted=True,
                    destination=str(self.root/'fail.wav'))
        with patch('reaper_render.executable', return_value=self.root/'reaper'), \
             patch('reaper_render.launch', side_effect=ValueError('host timed out')):
            with self.assertRaisesRegex(ValueError, 'timed out'):
                self.request('preview', **args)
        self.assertFalse(Path(args['destination']).exists())
        self.assertFalse(list(self.root.glob('qqd-preview-*')))
        self.assertEqual(mcp('render_status')['count'], 0)
        # A check must be safe even without an available host.
        with patch('reaper_render.executable', return_value=None), patch.object(subprocess, 'Popen') as launch:
            info = self.request('preview', mode='track', track='track-2')
            self.assertFalse(info['ready'])
            launch.assert_not_called()

    def test_native_saved_comparison(self):
        if not config.host:
            self.skipTest('pass --host for parameter readback and audio')
        name = 'VSTi: ReaSynth (Cockos)'
        listed = mcp('reaper_fx', action='catalog', trusted=True, role='instrument',
                     vendor='Cockos', search='ReaSynth')
        self.assertIn(name, [item['name'] for item in listed['plugins']])
        project = self.root/'with accompaniment.rpp'
        self.request('fx', action='add', trusted=True, name=name, track='track-1', destination=str(project))
        fx = dict(fx_id='track-1/fx0', trusted=True)
        params = self.request('fx', project, action='parameters', search='Attack', **fx)
        param = params['parameters'][0]
        changes = [dict(index=param['index'], name=param['name'], expect=param['normalized'], value=.5)]
        args = dict(action='render', mode='mix', track='track-1', trusted=True,
                    bars=[dict(bar=1), dict(bar=2)])
        a = self.request('preview', project, **args)
        b = self.request('preview', project, **args, changes=changes, fx_id=fx['fx_id'])
        diff = mcp('compare_renders', before=a['handle'], after=b['handle'])
        self.assertFalse(diff['difference']['silent'])
        mcp('release_render', handle=a['handle'])
        self.assertEqual(len(list(self.root.glob('*.rpp'))), 2)
        committed = self.root/'chosen.rpp'
        self.request('fx', project, action='set', changes=changes, destination=str(committed), **fx)
        c = self.request('preview', committed, **args)
        same = mcp('compare_renders', before=b['handle'], after=c['handle'])
        self.assertAlmostEqual(same['rms_delta_db'], 0, places=3)
        self.assertEqual(self.rows('note', project), self.rows('note', committed))
        self.assertEqual([p.name for p in self.root.glob('*.wav')], ['pulse.wav'])

    def test_no_host_fallback_or_overwrite(self):
        with patch('reaper_render.executable', return_value=None):
            result = self.request('preview', track='track-2', mode='track', end=.25)
            self.assertFalse(result['ready'])
            with self.assertRaises(ValueError):
                self.request('preview', track='track-2', mode='track', action='render', trusted=True)
        with self.assertRaises(ValueError):
            self.request('preview', track='track-2', mode='track', destination=str(self.wav))
        for param in ('preroll', 'tail', 'end'):
            with self.assertRaises(ValueError):
                self.request('preview', **{param:float('inf')})

    def test_preview_midi_evidence(self):
        clip = self.rows('clip')[0]['id']
        data = self.request('preview', mode='track', clip_id=clip)
        self.assertEqual(data['midi']['channels'], [1])
        self.assertEqual(data['midi']['pitch_range'], [60, 60])
        self.assertEqual(data['midi']['unmuted_source_notes'], 1)
        self.assertFalse(data['plugins_verified'])
        self.assertTrue(any('instrument' in w for w in data['warnings']))

    def test_vst3_identity(self):
        from plugin_state import make_preset
        from reaper_presets import load
        cid = '10AF'*8
        original = b'<VST "VST3i: Probe" probe.vst3 0 "" 0{' + cid.encode() + b'} ""\n>\n'
        path = self.root/'Probe.vstpreset'
        data = make_preset(cid, {b'Comp':b'opaque'})
        path.write_bytes(data)
        state, preset = load(dict(preset=str(path), preset_sha256=digest(path)), 'VST3i: Probe', original)
        self.assertEqual((state, preset), (original, data))
        path.write_bytes(make_preset('AF10'*8, {b'Comp':b'other'}))
        with self.assertRaises(ValueError):
            load(dict(preset=str(path), preset_sha256=digest(path)), 'VST3i: Probe', original)

    def test_small_presets_use_bounded_reads(self):
        from reaper_presets import read
        import io
        preset = self.root/'Small.vstpreset'
        preset.write_bytes(b'abc')
        before = digest(preset)
        sizes = []
        class Capture(io.BytesIO):
            def read(self, size=-1):
                sizes.append(size)
                return super().read(size)
        with patch.object(Path, 'open', return_value=Capture(b'abc')):
            self.assertEqual(read(str(preset), before)[1], b'abc')
        self.assertEqual(sizes, [4])
        with patch.object(Path, 'open', return_value=Capture(b'abcX')):
            with self.assertRaises(ValueError):
                read(str(preset), before)

    def test_reaper_scanned_vst3(self):
        import json
        import subprocess
        from plugin_state import make_preset
        import instrument_catalog
        if sys.platform == 'darwin':
            self.skipTest('Windows VST3 locations')
        folder = self.root/'VST3'
        folder.mkdir()
        voice = folder/'Kit Player.vst3'
        voice.touch()
        effect = folder/'Plate.vst3'
        effect.mkdir()
        bank = self.root/'Presets'
        bank.mkdir()
        cid, other = '0123' * 8, 'FABE' * 8
        for label, ident in [('Kick', cid), ('Room', other), ('Missing', 'A'*32)]:
            (bank/(label+'.vstpreset')).write_bytes(make_preset(ident, {b'Comp':b'state'}))
        title = 'Kit Player (Example) (32 out)'
        ini = self.root/'reaper-vstplugins64.ini'
        ini.write_text('[vstcache]\nKit_Player.vst3=0123,7{'+cid+','+title+'!!!VSTi\n'
                       'Plate.vst3=ABCD,3{'+other+',Plate (Example)\n'
                       'Gone.vst3=DEAD,4{'+('A'*32)+',Gone (Example)!!!VSTi\n'
                       '[xvst3_compat]\nPlate.vst3=ABCD,3{'+cid+',Wrong (Example)!!!VSTi\n', encoding='utf8')
        (self.root/'reaper.ini').touch()
        env = dict(CommonProgramFiles=str(self.root), APPDATA=str(self.root), LOCALAPPDATA=str(self.root))
        with patch.dict(os.environ, env), patch('reaper_render.executable', return_value=self.root/'reaper.exe'), \
             patch.object(subprocess,'Popen') as launch:
            args = dict(directory=str(bank), vendor='example')
            inst, = mcp('instrument_discover', plugin='kit player')['items']
            self.assertEqual(inst['cid'], cid)
            self.assertEqual(inst['discovered_via'], 'reaper_cache')
            item, = mcp('instrument_presets', **args)['items']
            self.assertEqual(item['file_name'], 'Kick.vstpreset')
            self.assertEqual(item['reaper_name'], 'VST3i: '+title)
            plan = mcp('reaper_preview', name=item['reaper_name'], mode='instrument',
                       phrase=midi(), preset_id=item['preset_id'])
            self.assertTrue(plan['preview_only_override'])
            seen, = project_api.execute(dict(op='instrument.presets', role='effect', **args))['items']
            self.assertEqual(seen['cid'], other)
            self.assertEqual(seen['role'], 'effect')
            self.assertEqual(item['role'], 'instrument')
            self.assertEqual(mcp('instrument_presets', role='all', **args)['total'], 2)
            with self.assertRaises(ValueError):
                mcp('instrument_presets', role='effect', programs=True, cid=other)
            with patch('reaper_render.executable', return_value=None):
                self.assertEqual(mcp('instrument_presets', **args)['total'], 0)
            # REAPER's filename keys are lossy. Never guess between two binaries.
            duplicate = folder/'Kit_Player.vst3'
            duplicate.touch()
            self.assertEqual(mcp('instrument_presets', **args)['total'], 0)
            duplicate.unlink()
            voice.unlink()
            self.assertEqual(mcp('instrument_presets', **args)['total'], 0)
            # Real module metadata must win over stale or conflicting scan records.
            info = effect/'Contents/Resources/moduleinfo.json'
            info.parent.mkdir(parents=True)
            info.write_text(json.dumps({'Classes':[{'Category':'Audio Module Class', 'CID':'B'*32,
                              'Name':'New Plate', 'Sub Categories':['Fx']}]}), encoding='utf8')
            self.assertFalse(any(row['cid']==other for row in instrument_catalog.inventory(include_effects=True)))
            info.write_text(json.dumps({'Classes':[{'Category':'Audio Module Class', 'CID':other,
                            'Name':'Primary', 'Vendor':'Known', 'Sub Categories':['Fx']}]}), encoding='utf8')
            primary, = mcp('instrument_presets', directory=str(bank), role='all')['items']
            self.assertEqual((primary['plugin'], primary['vendor']), ('Primary', 'Known'))
            self.assertEqual(primary['reaper_name'], 'VST3: Plate (Example)')
            launch.assert_not_called()

    def test_jsfx_library(self):
        import reaper_fx
        from reaper_presets import load
        folder = self.root/'Effects'/'My Effects'
        folder.mkdir(parents=True)
        script = folder/'Plate.jsfx'
        script.write_text('desc:My Plate\nslider1:1<0,1>Mix\n', encoding='utf8')
        bank = folder/'Plate.jsfx.rpl'
        identity = 'My Effects/Plate.jsfx'
        bank.write_text('<REAPER_PRESET_LIBRARY `JS: '+identity+'`\n  <PRESET "Room"\n'
                        '    MC41IC0gLQ==\n  >\n>\n', encoding='utf8')
        state = b'<JS "My Effects/Plate.jsfx" ""\n  1 - -\n>\n'
        (self.root/'reaper.ini').touch()
        title = 'JS: My Plate'
        args = dict(action='presets', trusted=True, name=title)
        js = dict(name=title, identifier=identity, role='effect', format='JS', vendor='')
        entries = [js]
        with patch('reaper_fx.executable', return_value=self.root/'reaper.exe'), \
             patch.object(reaper_fx, '_catalog', return_value=dict(plugins=entries)), \
             patch('subprocess.Popen') as launch:
            row, = mcp('reaper_fx', **args)['presets']
            self.assertEqual(row['name'], 'Room')
            key = dict(preset_id=row['preset_id'])
            _, preset = load(key, identity, state)
            self.assertEqual(preset.filename, 'js-My Effects_Plate_jsfx.ini')
            self.assertEqual(preset.data, b'0.5 - -')
            with self.assertRaises(ValueError):
                load(key, 'other/Plate.jsfx', state)
            with self.assertRaises(ValueError):
                load(key, identity, b'<VST "VST: Plate"\n>\n')
            preset.stage(self.root)
            bank.unlink()
            result = mcp('reaper_fx', **dict(args, name=identity))
            self.assertEqual((result['origin'], result['total']), ('profile', 1))
            self.assertEqual(load(dict(preset_id=result['presets'][0]['preset_id']), identity, state)[1].data,
                             preset.data)
            entries.append(dict(js, identifier='other/Plate.jsfx'))
            with self.assertRaises(ValueError):
                mcp('reaper_fx', **args)
            self.assertEqual(mcp('reaper_fx', **dict(args, name='JS: '+identity))['presets'], result['presets'])
            # REAPER flattens dots and slashes in the personal preset filename.
            entries[1]['identifier'] = 'My Effects_Plate.jsfx'
            with self.assertRaisesRegex(ValueError, 'share'):
                mcp('reaper_fx', **dict(args, name=identity))
            bank.write_text('<REAPER_PRESET_LIBRARY "JS: '+identity+'"\n  <PRESET "Hall"\n'
                            '    MC41IC0gLQ==\n  >\n>\n', encoding='utf8')
            external = mcp('reaper_fx', **dict(args, name=identity, preset=str(bank)))
            self.assertEqual(external['presets'][0]['name'], 'Hall')
            entries.pop()
            for bad in ('../other', 'C:/other', '/absolute', 'a//b', 'a/../../b'):
                js['identifier'] = bad
                with self.assertRaises(ValueError):
                    mcp('reaper_fx', **args)
            launch.assert_not_called()

    def test_jsfx_dependencies(self):
        import reaper_jsfx
        from reaper_presets import chain
        from reaper_project import compose
        script = self.root/'Effects'/'custom'/'gain.jsfx'
        script.parent.mkdir(parents=True)
        script.write_text('desc:Gain\nimport gain.jsfx-inc\n', encoding='utf8')
        slot = b'<JS "custom/gain.jsfx" ""\n  1 - -\n>\n'
        raw, _, _ = compose([dict(name='Track', items=[dict(type='wav', path=str(self.wav),
                                                           length_seconds=1)])], 120)
        src = self.root/'custom.rpp'
        src.write_bytes(raw.replace(b'    <ITEM', b'    <FXCHAIN\n'+chain(slot)+b'    >\n    <ITEM', 1))
        (self.root/'reaper.ini').touch()
        with patch('reaper_render.executable', return_value=self.root/'reaper.exe'), patch('subprocess.Popen') as job:
            args = dict(mode='track', track='track-1', action='check')
            check = self.request('preview', src, **args)
            self.assertFalse(check['ready'])
            self.assertIn('gain.jsfx-inc', ' '.join(check['blocking']))
            self.assertTrue(self.request('preview', src, mode='dry', track='track-1')['ready'])
            lib = script.with_suffix('.jsfx-inc')
            lib.write_text('function gain(x) (x);\n', encoding='utf8')
            self.assertTrue(self.request('preview', src, **args)['ready'])
            target = self.root/'temp'
            (script.parent/'sample.wav').write_bytes(b'not a script')
            reaper_jsfx.prepare(self.root, target, ['custom/gain.jsfx'])
            self.assertEqual({f.name for f in target.rglob('*') if f.is_file()}, {script.name, lib.name})
            (self.root/'Effects'/'common.jsfx-inc').write_bytes(lib.read_bytes())
            script.write_text('desc:Gain\nimport ../common.jsfx-inc\n', encoding='utf8')
            self.assertTrue(self.request('preview', src, **args)['ready'])
            script.write_text('desc:Gain\nimport ../../outside\n', encoding='utf8')
            self.assertFalse(self.request('preview', src, **args)['ready'])
            script.unlink()
            self.assertFalse(self.request('preview', src, **args)['ready'])
            job.assert_not_called()

    def test_native_jsfx(self):
        if not config.host:
            self.skipTest('pass --host to verify a custom JSFX and its preset')
        import base64
        folder = self.root/'Effects'/'Test FX'
        folder.mkdir(parents=True)
        script = folder/'gain.jsfx'
        (folder/'gain.jsfx-inc').write_text('@init\nfunction scale(x, g) (x * g;);\n', encoding='utf8')
        script.write_text('desc:Test Gain\nslider1:0.5<0,1,0.01>Gain\nimport gain.jsfx-inc\n'
                          '@sample\nspl0=scale(spl0,slider1); spl1=scale(spl1,slider1);\n', encoding='utf8')
        state = base64.b64encode(b'0.250000'+b' -'*63).decode()
        bank = folder/'gain.jsfx.rpl'
        bank.write_text('<REAPER_PRESET_LIBRARY "JS: Test FX/gain.jsfx"\n'
                        '  <PRESET Quarter\n    '+state+'\n  >\n>\n', encoding='utf8')
        original = digest(script), digest(bank)
        base, dest = self.root/'before.rpp', self.root/'quarter.rpp'
        with patch('reaper_fx.profile_for', return_value=self.root), \
             patch('reaper_render.profile_for', return_value=self.root), \
             patch('reaper_preset_library.profile_for', return_value=self.root):
            found = mcp('reaper_fx', action='presets', name='JS: Test Gain', trusted=True, refresh=True)
            row, = found['presets']
            self.request('fx', action='add', name='JS: Test FX/gain.jsfx', track='track-2',
                         trusted=True, destination=str(base))
            slot = dict(fx_id='track-2/fx0', preset_id=row['preset_id'])
            args = dict(action='render', mode='track', track='track-2', end=1, trusted=True)
            trial = self.request('preview', base, **args, **slot)
            self.assertAlmostEqual(trial['metrics']['rms_dbfs'], -30.103, places=1)
            # Simulate an earlier import in the test profile. Switch sources for the save.
            from instrument_catalog import decode
            from reaper_preset_library import resolve
            _, preset = resolve(decode(row['preset_id']), 'JS: Test FX/gain.jsfx')
            preset.stage(self.root)
            imported = mcp('reaper_fx', action='presets', name='Test FX/gain.jsfx', trusted=True)
            self.assertEqual(imported['origin'], 'profile')
            slot['preset_id'] = imported['presets'][0]['preset_id']
            saved = self.request('fx', base, action='load_preset', trusted=True, destination=str(dest), **slot)
            self.assertTrue(saved['result']['isolated_slot_reloaded'])
            self.assertEqual(saved['result']['preset_name'], 'Quarter')
            reopened = self.request('preview', dest, **args)
            diff = mcp('compare_renders', before=trial['handle'], after=reopened['handle'])
            self.assertTrue(diff['difference']['near_silent'])
            self.assertEqual((digest(script), digest(bank)), original)

    def test_native_reaper_library(self):
        if not config.host:
            self.skipTest('pass --host to verify REAPER library readback')
        import reaper_render
        library = reaper_render.executable().parent/'Plugins/FX/reaeq.dll.rpl'
        if not library.is_file():
            self.skipTest('Requires the bundled ReaEQ preset library')
        name = 'VST: ReaEQ (Cockos)'
        fingerprint = digest(library)
        found = mcp('reaper_fx', action='presets', name=name, trusted=True,
                    preset=str(library), search='Basic 11 band')
        self.assertEqual(found['origin'], 'rpl')
        chosen = next(row for row in found['presets'] if 'Cymbals' in row['name'])
        base, dest = self.root/'eq.rpp', self.root/'chosen.rpp'
        self.request('fx', action='add', name=name, track='track-2', trusted=True, destination=str(base))
        before = digest(base)
        slot = dict(fx_id='track-2/fx0', preset_id=chosen['preset_id'])
        args = dict(action='render', mode='track', track='track-2', end=1, trusted=True)
        trial = self.request('preview', base, **args, **slot)
        saved = self.request('fx', base, action='load_preset', trusted=True, destination=str(dest), **slot)
        self.assertTrue(saved['result']['isolated_slot_reloaded'])
        self.assertEqual(saved['result']['preset_name'], chosen['name'])
        self.assertEqual(dest.read_bytes().count(b'PRESETNAME '), 1)
        reopened = self.request('preview', dest, **args)
        self.assertTrue(trial['usable'] and reopened['usable'])
        delta = mcp('compare_renders', before=trial['handle'], after=reopened['handle'])
        self.assertTrue(delta['difference']['near_silent'])
        self.assertEqual((digest(base), digest(library)), (before, fingerprint))

    def test_reaper_libraries(self):
        import reaper_fx
        from reaper_presets import load
        name = 'VST: Plate (Example)'
        fx = self.root/'Plate.dll'
        fx.touch()
        (self.root/'reaper.ini').touch()
        cfg = self.root/'presets'
        cfg.mkdir()
        profile = cfg/'vst-Plate.ini'
        bundled = self.root/'Plate.dll.rpl'
        ext = self.root/'Other.rpl'
        header = '<REAPER_PRESET_LIBRARY `'+name+'`\n'
        block = '  <PRESET "Room"\n    YWJjZA==\n    YQ==\n  >\n'
        bundled.write_text(header+block+'>\n', encoding='utf8')
        ext.write_text(header+block+block.replace('YQ==','Yg==')+'>\n', encoding='utf8')
        state = b'<VST "VST: Plate (Example)" Plate.dll 0 "" 0 ""\nYWJjZA==\n>\n'
        plugin = dict(name=name, identifier=str(fx), role='effect', format='VST', vendor='Example')
        args = dict(action='presets', trusted=True, name=name)
        def pick(row):
            return load(dict(preset_id=row['preset_id']), name, state)[1]
        with patch('reaper_fx.executable', return_value=self.root/'reaper.exe'), \
             patch.object(reaper_fx, '_catalog', return_value=dict(plugins=[plugin])), \
             patch('subprocess.Popen') as launch:
            stock = mcp('reaper_fx', **args)
            self.assertEqual(stock['origin'], 'factory')
            self.assertEqual(pick(stock['presets'][0]).data, b'abcda')
            ini = '[General]\nNbPresets=1\n[Preset0]\nName=已导入\nLen=5\nData=6162636462EC\n'.encode()
            profile.write_bytes(ini)
            current = mcp('reaper_fx', **args, search='导入')
            self.assertEqual((current['origin'],current['total']), ('profile',1))
            row, = current['presets']
            self.assertEqual(pick(row).data, b'abcdb')
            bank = project_api.execute(dict(op='reaper.fx', **args, preset=str(ext), limit=1))
            self.assertEqual((bank['matched'],bank['next_offset']), (2,1))
            second, = mcp('reaper_fx', **args, preset=str(ext), offset=1)['presets']
            self.assertNotEqual(second['preset_id'], bank['presets'][0]['preset_id'])
            self.assertEqual(pick(second).data, b'abcdb')
            with self.assertRaises(ValueError):
                load(dict(preset_id=second['preset_id']), name, state.replace(b'YWJjZA==', b'ZWZnaA=='))
            with self.assertRaises(ValueError):
                load(dict(preset_id=second['preset_id']), 'VST: Other', state)
            self.assertEqual(profile.read_bytes(), ini)
            profile.write_bytes(ini.replace(b'EC',b'00'))
            with self.assertRaises(ValueError):
                pick(row)
            with self.assertRaises(ValueError):
                pick(mcp('reaper_fx', **args)['presets'][0])
            for raw in [header+block, header.replace('Plate','Other')+block+'>',
                        header+block.replace('YQ==','<TRACK')+'>']:
                ext.write_text(raw, encoding='utf8')
                with self.assertRaises(ValueError):
                    mcp('reaper_fx', **args, preset=str(ext))
            with self.assertRaises(ValueError):
                pick(second)
            launch.assert_not_called()

    def test_standard_query_without_database(self):
        import instrument_catalog
        from plugin_state import make_preset
        cid = '12AB' * 8
        folder = self.root/'standards'
        folder.mkdir()
        file = folder/'Warm Piano.vstpreset'
        file.write_bytes(make_preset(cid, {b'Comp':b'standard'}))
        inventory = [dict(cid=cid, plugin='Probe', vendor='Example')]
        prefs = self.root/'prefs'
        with patch.dict(os.environ, QQ_DADDY_SETTINGS_DIR=str(prefs)), \
             patch.object(instrument_catalog, 'inventory', return_value=inventory):
            hit, = mcp('instrument_presets', query='piano', directory=str(folder))['items']
            preset = dict(preset_id=hit['preset_id'])
            plan = mcp('reaper_preview', name='VST3i: Probe (Example)', phrase=midi(), mode='instrument', **preset)
            self.assertTrue(plan['preview_only_override'])
            self.assertFalse(prefs.exists())
            with self.assertRaises(ValueError):
                mcp('reaper_preview', name='VST3i: Probe (Example)', phrase=midi(), mode='instrument',
                    preset=str(file), **preset)
            file.write_bytes(make_preset(cid, {b'Comp':b'changed'}))
            with self.assertRaises(ValueError):
                mcp('reaper_preview', name='VST3i: Probe (Example)', phrase=midi(), mode='instrument', **preset)
            self.assertFalse(prefs.exists())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', type=Path)
    config, rest = parser.parse_known_args()
    if config.host:
        os.environ['QQ_DADDY_REAPER'] = str(config.host.resolve(strict=True))
    unittest.main(argv=[sys.argv[0], *rest])
