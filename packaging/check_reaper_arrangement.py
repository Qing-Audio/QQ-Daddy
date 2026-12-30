"""Saved REAPER through project API and MCP. Only --host starts separate REAPER instances."""
import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

app = Path(__file__).resolve().parents[1] / 'App'
sys.path[:0] = [str(app), str(app/'prism')]

import mcp_hosts
import project_api

host = None


def mcp(tool, **args):
    request = dict(jsonrpc='2.0', id=1, method='tools/call', params=dict(name=tool, arguments=args))
    result = mcp_hosts.response(request)['result']
    if result.get('isError'):
        raise ValueError(result['content'][0]['text'])
    return result['structuredContent']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def midi():
    return dict(type='midi', name='旋律', length_ticks=1920, position_seconds=.25,
                events=[dict(kind='note', channel=1, start_tick=0, duration_ticks=480,
                             pitch=60, velocity=92)])


class Saved(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='RPP arrangement ')
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.src = self.root/'original.rpp'
        self.wav = self.root/'pulse.wav'
        with wave.open(str(self.wav), 'wb') as f:
            f.setparams((1, 2, 48000, 0, 'NONE', ''))
            f.writeframes(b'\0\0'*12000+b'\0\x20'+b'\0\0'*35999)
        project_api.execute(dict(op='reaper.create', destination=str(self.src), bpm=120,
                                 tracks=[dict(name='Twin',items=[midi()]), dict(name='Twin')]))

    def rows(self, path, kind):
        return mcp('project_query', source=str(path), kind=kind, limit=100)['items']

    def edit(self, operation, source=None, cli=False, **args):
        src = source or self.src
        dest = self.root/('saved-'+str(len(list(self.root.glob('*.rpp'))))+'.rpp')
        before = digest(src)
        q = dict(source=str(src), source_sha256=before, destination=str(dest), **args)
        try:
            data = (project_api.execute(dict(q, op='reaper.'+operation)) if cli else mcp('reaper_'+operation, **q))
        except ValueError:
            self.assertFalse(dest.exists())
            raise
        finally:
            self.assertEqual(digest(src),before)
        self.assertEqual(data['result']['destination_sha256'], digest(dest))
        return dest

    def test_mcp_create(self):
        dest = self.root/'test.rpp'
        mcp('reaper_create',destination=str(dest),tracks=[dict(name='Violin',items=[midi()])])
        self.assertEqual(self.rows(dest,'note')[0]['values']['pitch'],60)
        with self.assertRaises(ValueError):
            mcp('reaper_create',destination=str(dest),tracks=[dict(name='Other')])
        self.assertEqual(self.rows(dest,'track')[0]['values']['NAME'],'Violin')


    def test_add_and_remove_expression(self):
        clip = self.rows(self.src,'clip')[0]['id']
        added = self.edit('events',insert=[
            dict(kind='cc',clip_id=clip,start_tick=240,channel=2,controller=11,value=78),
            dict(kind='automation',track='track-2',lane='volume',seconds=.5,value=.3)])
        cc, = self.rows(added,'cc')
        self.assertEqual((cc['values']['controller'],cc['values']['value']),(11,78))
        clean = self.edit('events',added,delete=[dict(id=cc['id'],expect=cc['values'])])
        self.assertFalse(self.rows(clean,'cc'))
        self.assertEqual(self.rows(clean,'automation')[0]['values']['value'],.3)
        self.assertEqual(self.rows(clean,'note'),self.rows(self.src,'note'))


    def test_fx_requires_trust(self):
        for action in ('catalog','add','parameters','set'):
            with self.assertRaisesRegex(ValueError,'Confirm trusted'):
                mcp('reaper_fx',action=action,trusted=False)
        for invalid in ('live','run_script'):
            with self.assertRaises(ValueError):
                mcp('reaper_fx',action=invalid,trusted=True)


    def test_native_instrument(self):
        if not host:
            self.skipTest('pass --host to run REAPER')
        instrument = 'VSTi: ReaSynth (Cockos)'
        catalog = mcp('reaper_fx', action='catalog', trusted=True,search='ReaSynth')
        self.assertIn(instrument, [p['name'] for p in catalog['plugins']])
        synth = self.edit('fx',action='add',trusted=True,name=instrument,track='track-1')
        fx = self.rows(synth,'fx')[0]['id']
        params = mcp('reaper_fx',action='parameters',trusted=True,source=str(synth),
                     source_sha256=digest(synth),fx_id=fx)
        attack = params['parameters'][0]
        self.assertEqual(attack['name'],'Attack')
        tuned = self.edit('fx',synth,action='set',trusted=True,fx_id=fx,
                          changes=[dict(index=0,name='Attack',expect=attack['normalized'],value=.33)])
        self.assertEqual(self.rows(tuned,'note'),self.rows(self.src,'note'))
        self.assertNotEqual(self.rows(tuned,'fx'),self.rows(synth,'fx'))


    def test_append_audio_and_midi(self):
        raw = self.src.read_bytes()
        raw = raw[:-2]+b'  <EXTENSIONS\n    <THIRD_PARTY\n      KEEP 0.45\n    >\n  >\n>\n'
        self.src.write_bytes(b'\xef\xbb\xbf'+raw.replace(b'\n',b'\r\n'))
        wav = dict(type='wav',path=str(self.wav),length_seconds=.75)
        tracks = [dict(name='音频',items=[wav]),dict(name='弦乐',items=[midi()])]
        for cli in (False,True):
            out = self.edit('tracks',cli=cli,action='append',tracks=tracks)
            self.assertEqual([r['values']['NAME'] for r in self.rows(out,'track')],
                             ['Twin','Twin','音频','弦乐'])
            self.assertEqual([r['values']['source_type'] for r in self.rows(out,'clip')],
                             ['MIDI','WAVE','MIDI'])
            self.assertEqual(len(self.rows(out,'note')),2)
            self.assertTrue(out.read_bytes().startswith(b'\xef\xbb\xbf'))
            self.assertNotIn(b'\n',out.read_bytes().replace(b'\r\n',b''))
            self.assertTrue(out.read_bytes().endswith(self.src.read_bytes().split(b'<EXTENSIONS')[-1]))
        with self.assertRaises(ValueError):
            self.edit('tracks',action='append',tracks=[dict(name='bad\n>\n<TRACK')])


    def test_insert_clips(self):
        wav = dict(type='wav',path=str(self.wav),position_seconds=3,offset_seconds=.2,
                   fadein_seconds=.05, length_seconds=.6)
        out = self.edit('clips',edits=[dict(action='add',track='track-2',item=wav),
                                     dict(action='add',track='track-1',item=dict(midi(),position_seconds=5))])
        self.assertEqual([(r['track'],r['values']['POSITION'],r['values']['LENGTH'])
                          for r in self.rows(out,'clip')],[('track-1',.25,1),('track-1',5,1),('track-2',3,.6)])
        self.assertEqual(len(self.rows(out,'note')),2)
        self.assertEqual(self.rows(out,'clip')[2]['values']['fadein_seconds'],.05)
        with self.assertRaises(ValueError):
            self.edit('clips',edits=[dict(action='add',track='track-2',item=dict(wav,length_seconds=2))])


    def test_duplicate_move_and_delete_independent_items(self):
        wav = dict(type='wav',path=str(self.wav),position_seconds=3,fadeout_seconds=.15)
        first = self.edit('clips',edits=[dict(action='add',track='track-2',item=wav)])
        m,a = self.rows(first,'clip')
        copied = self.edit('clips',first,edits=[
            dict(action='copy',clip_id=m['id'],track='track-2',position_seconds=4),
            dict(action='copy',clip_id=a['id'],track='track-1',position_seconds=6)])
        notes = self.rows(copied,'note')
        self.assertEqual([r['track'] for r in notes],['track-1','track-2'])
        edit = self.edit('events',copied,changes=[dict(id=notes[1]['id'],parameter='pitch',expect=60,value=68)])
        delta = self.rows(edit,'note')
        self.assertEqual([n['values']['pitch'] for n in delta],[60,68])
        m,b,a,n = self.rows(edit,'clip')
        out = self.edit('clips',edit,cli=True,edits=[
            dict(action='move',clip_id=n['id'],track='track-1',position_seconds=9),
            dict(action='move',clip_id=b['id'],position_seconds=2),
            dict(action='delete',clip_id=m['id']),dict(action='delete',clip_id=a['id'])])
        moved = self.rows(out,'clip')
        self.assertEqual([(x['track'],x['values']['POSITION']) for x in moved],[('track-1',2),('track-1',9)])
        self.assertEqual(moved[0]['values']['fadeout_seconds'],.15)
        self.assertEqual(self.rows(out,'note')[0]['values']['pitch'],68)
        self.assertTrue(self.wav.exists())

    def test_copies_have_fresh_identities(self):
        tag=b'{55555555-0000-0000-0000-000000000005}'
        existing = self.rows(self.src,'clip')[0]['values']['guid'].encode()
        raw=self.src.read_bytes().replace(b'      IGUID '+existing, b'      IID 1\n      IGUID '+tag)
        raw=raw.replace(b'        HASDATA',b'        POOLEDEVTS '+tag+b'\n        GUID '+tag+b'\n        HASDATA')
        self.src.write_bytes(raw)
        copy=dict(action='copy',clip_id='node/2',position_seconds=7)
        out=self.edit('clips',edits=[copy])
        self.assertEqual(out.read_bytes().count(tag),3)
        self.assertEqual(out.read_bytes().count(b'IID 1'),1)
        self.assertEqual([c['values']['midi_editable'] for c in self.rows(out,'clip')],[True,True])
        for edits in ([dict(copy,clip_id='node/1')],[dict(copy,position_seconds=-1)],
                      [dict(copy,track='track-9')],[copy,dict(action='delete',clip_id='node/2')]):
            with self.assertRaises(ValueError):
                self.edit('clips',edits=edits)


    def test_reorder_with_routing_folders_colors_and_groups(self):
        # The second track receives from the first. Both deliberately have the same name.
        secret = b'    <FXCHAIN\n      BYPASS 0 0 0\n      <JS "dummy"\n        STATE 77\n      >\n      WAK 0 0\n    >\n'
        raw=self.src.read_bytes().replace(b'    <ITEM',secret+b'    <ITEM')
        i=raw.rindex(b'    NAME')
        extra=b'    AUXRECV 0 0 1 0 0 0 0 0 0 -1:U 0 -1 \'\'\n    GROUP_FLAGS 1 1 8 8\n'
        self.src.write_bytes(raw[:i]+extra+raw[i:])
        layout=[dict(name='弦乐',depth=0,color='#123456'),
                dict(track='track-2',depth=1,volume_group=2),
                dict(name='上方声部',depth=1),
                dict(track='track-1',depth=2,volume_group=2),
                dict(name='Bass',depth=0)]
        out=self.edit('tracks',action='layout',tracks=layout)
        tracks=[r['values'] for r in self.rows(out,'track')]
        self.assertEqual([r['depth'] for r in tracks],[0,1,1,2,0])
        self.assertEqual([r['folder_delta'] for r in tracks],[1,0,1,-2,0])
        self.assertEqual(tracks[0]['color'],'#123456')
        self.assertEqual(tracks[1]['volume_groups'],[1,2])
        self.assertEqual(tracks[3]['volume_groups'],[2])
        data=out.read_bytes()
        self.assertIn(b'GROUP_FLAGS 3 3 8 8',data)
        self.assertIn(b'AUXRECV 3 0 1 0 0 0 0 0 0 -1:U 0 -1',data)
        self.assertIn(secret,data)
        self.assertEqual(self.rows(out,'fx')[0]['track'],'track-4')
        self.assertEqual(self.rows(out,'note')[0]['track'],'track-4')
        for bad in (layout[:3],layout+[layout[1]], [dict(layout[0],depth=1)]+layout[1:],
                    [dict(layout[0],color='blue')]+layout[1:]):
            with self.assertRaises(ValueError):
                self.edit('tracks',action='layout',tracks=bad)

    def test_append_folder(self):
        out=self.edit('tracks',action='append',tracks=[dict(name='Strings',color='#00BB11'),
                     dict(name='Violin',depth=1),dict(name='Cello',depth=1)])
        self.assertEqual([r['values']['depth'] for r in self.rows(out,'track')],[0,0,0,1,1])
        self.assertEqual(self.rows(out,'track')[2]['values']['color'],'#00BB11')


    def test_markers_and_overlapping_regions(self):
        out=self.edit('markers',edits=[
            dict(action='add',kind='marker',name='主歌',position_seconds=.5),
            dict(action='add',kind='region',name='副歌 "A"',position_seconds=2,end_seconds=5,color='#225566'),
            dict(action='add',kind='region',name='Strings',position_seconds=4,end_seconds=7)])
        m,=self.rows(out,'marker')
        r,s=self.rows(out,'region')
        self.assertEqual((r['values']['name'],r['values']['color']),('副歌 "A"','#225566'))
        other=self.edit('markers',out,cli=True,edits=[
            dict(action='update',id=m['id'],name='前奏 A',position_seconds=.25,color='#112233'),
            dict(action='update',id=r['id'],end_seconds=6),dict(action='delete',id=s['id'])])
        point,=self.rows(other,'marker')
        self.assertEqual((point['values']['name'],point['seconds']),('前奏 A',.25))
        region,=self.rows(other,'region')
        self.assertEqual((region['id'],region['seconds'],region['values']['end_seconds']),(r['id'],2,6))
        self.assertEqual(self.rows(out,'note'),self.rows(other,'note'))
        for edit in [dict(action='update',id=r['id'],end_seconds=1),
                     dict(action='add',kind='marker',name='Bad',position_seconds=1,end_seconds=2),
                     dict(action='update',id=m['id'],name='oops\n>'),dict(action='delete',id='region-999')]:
            with self.assertRaises(ValueError):
                self.edit('markers',out,edits=[edit])

    def test_native_marker_attributes_survive(self):
        header=b'  MARKER 9 1 "Guitar A" 1 22426642 1 R {11111111-1111-1111-1111-111111111111} 0 1\n'
        self.src.write_bytes(self.src.read_bytes().replace(b'  <TRACK', header+b'  MARKER 9 3 "" 1\n  <TRACK',1))
        region,=self.rows(self.src,'region')
        out=self.edit('markers',edits=[dict(action='update',id=region['id'],name='Chorus')])
        self.assertIn(header.replace(b'Guitar A',b'Chorus'),out.read_bytes())
        self.assertEqual(self.rows(out,'region')[0]['values']['color'],'#123456')


    def test_delete_only_requested_slot(self):
        def slot(name):
            return (b'      BYPASS 0 0 0\n      <VST "'+name+b'" fake.dll 0\n        DATA\n'
                    b'      >\n      WAK 0 0\n')
        chain=(b'    <FXCHAIN\n      SHOW 0\n      LASTSEL 2\n'+slot(b'A')+
               slot(b'B')+slot(b'C')+b'    >\n')
        raw=self.src.read_bytes().replace(b'    <ITEM',chain+b'    <ITEM')
        self.src.write_bytes(raw)
        target = dict(action='delete',trusted=True,fx_id='track-1/fx1',expect='B')
        out=self.edit('fx',**target)
        self.assertEqual(out.read_bytes(),raw.replace(slot(b'B'),b'').replace(b'LASTSEL 2',b'LASTSEL 1'))
        self.assertEqual([r['values']['name'] for r in self.rows(out,'fx')],['A','C'])
        with self.assertRaises(ValueError):
            self.edit('fx',**dict(target,expect='C'))
        with self.assertRaises(ValueError):
            self.edit('fx',**dict(target,trusted=False))
        self.src.write_bytes(raw.replace(b'      WAK',b'      <PARMENV 0\n      >\n      WAK',1))
        with self.assertRaises(ValueError):
            self.edit('fx',**target)


    def test_native_replace(self):
        if not host:
            self.skipTest('pass --host to run REAPER')
        eq='VST: ReaEQ (Cockos)'
        compressor='VST: ReaComp (Cockos)'
        synth='VSTi: ReaSynth (Cockos)'
        first=self.edit('fx',action='add',trusted=True,name=synth,track='track-1')
        second=self.edit('fx',first,action='add',trusted=True,name=eq,track='track-1')
        original=self.rows(second,'fx')
        changed=self.edit('fx',second,action='replace',trusted=True,name=compressor,
                          expect=eq,fx_id=original[1]['id'])
        slots=self.rows(changed,'fx')
        self.assertEqual(slots[0],original[0])
        self.assertEqual(slots[1]['values']['name'],compressor)
        deleted=self.edit('fx',changed,action='delete',trusted=True,expect=compressor,fx_id=slots[1]['id'])
        self.assertEqual(self.rows(deleted,'fx'),[original[0]])
        for project in (changed,deleted):
            path=project.with_suffix('.wav')
            args=dict(source=str(project),destination=str(path),start=0,end=1.5,sample_rate=48000)
            checked=mcp('reaper_render',action='check',**args)
            rendered=mcp('reaper_render',action='render',source_sha256=checked['source_sha256'],trusted=True,**args)
            self.assertTrue(rendered['verification']['file_verified'])
            self.assertFalse(rendered['verification']['silent'])
            self.assertEqual(rendered['verification']['frames'],72000)
        # Exercise an instrument as the replacement, then remove the last slot.
        rebuilt=self.edit('fx',changed,action='delete',trusted=True,expect=synth,fx_id=slots[0]['id'])
        self.assertEqual(self.rows(rebuilt,'fx')[0]['values']['name'],compressor)
        instrument=self.edit('fx',rebuilt,action='replace',trusted=True,name=synth,
                             expect=compressor,fx_id='track-1/fx0')
        self.assertEqual(self.rows(instrument,'fx')[0]['values']['name'],synth)
        empty=self.edit('fx',instrument,action='delete',trusted=True,expect=synth,fx_id='track-1/fx0')
        self.assertEqual(self.rows(empty,'fx'),[])
        self.assertEqual(self.rows(empty,'note'),self.rows(self.src,'note'))

    def test_replace_requires_expected_slot(self):
        with self.assertRaisesRegex(ValueError,'FX ID|FX slot name'):
            self.edit('fx',action='replace',trusted=True,name='VST: ReaEQ (Cockos)',expect='old',
                      fx_id='track-2/fx0')


    def test_note_velocity_bend_and_cc_curves(self):
        clip=self.rows(self.src,'clip')[0]['id']
        n=self.rows(self.src,'note')[0]
        modified=self.edit('events',changes=[
            dict(id=n['id'],parameter='pitch',expect=60,value=64),
            dict(id=n['id'],parameter='velocity',expect=92,value=111),
            dict(id=n['id'],parameter='start_tick',expect=0,value=240)],
            insert=[dict(kind='note',clip_id=clip,start_tick=0,duration_ticks=240,pitch=64,velocity=52,channel=1),
                    dict(kind='cc',clip_id=clip,start_tick=120,controller=11,value=96,shape=5,tension=-.3,channel=1),
                    dict(kind='pitch_bend',clip_id=clip,start_tick=180,value=9216,channel=1)])
        self.assertEqual([(n['values']['pitch'],n['values']['velocity']) for n in self.rows(modified,'note')],
                         [(64,52),(64,111)])
        cc=self.rows(modified,'cc')[0]
        bend=self.rows(modified,'pitch_bend')[0]
        self.assertEqual((cc['values']['shape'],cc['values']['tension']),(5,-.3))
        updated=self.edit('events',modified,changes=[
            dict(id=cc['id'],parameter='value',expect=96,value=65),
            dict(id=bend['id'],parameter='value',expect=9216,value=4095)])
        self.assertEqual(self.rows(updated,'cc')[0]['values']['value'],65)
        self.assertEqual(self.rows(updated,'pitch_bend')[0]['values']['value'],4095)
        self.assertEqual(self.rows(updated,'note'),self.rows(modified,'note'))

    def test_input_guards_for_saved_tools(self):
        for key,args in [('tracks',dict(action='append',tracks=[dict(name='Piano')])),
                         ('clips',dict(edits=[dict(action='delete',clip_id='node/2')])),
                         ('markers',dict(edits=[dict(action='add',kind='marker',position_seconds=1,name='Solo')])),
                         ('events',dict(changes=[dict(id='node/1',parameter='volume',expect=1,value=.2)]))]:
            src=str(self.src)
            sibling=self.root/'new.rpp'
            self.assertFalse(sibling.exists())
            before=digest(self.src)
            with self.assertRaises(ValueError):
                mcp('reaper_'+key,source=src,destination=str(sibling),source_sha256='f'*64,**args)
            self.assertFalse(sibling.exists())
            with self.assertRaises(ValueError):
                mcp('reaper_'+key,source=src,destination=src,source_sha256=before,**args)
            self.assertEqual(before,digest(self.src))
            folder=self.root/'other'
            folder.mkdir(exist_ok=True)
            with self.assertRaises(ValueError):
                mcp('reaper_'+key,source=src,destination=str(folder/'other.rpp'),source_sha256=before,**args)
            self.assertFalse((folder/'other.rpp').exists())


    def test_native_reopen(self):
        if not host:
            self.skipTest('pass --host to run REAPER')
        from reaper_render import prepare_profile
        # Create a receive from track 1 into track 2 before reordering the two.
        raw=self.src.read_bytes()
        i=raw.rindex(b'    NAME')
        self.src.write_bytes(raw[:i]+b"    AUXRECV 0 0 1 0 0 0 0 0 0 -1:U 0 -1 ''\n"+raw[i:])
        a=self.edit('tracks',action='layout',tracks=[
            dict(track='track-2'),dict(name='Strings',color='#123456'),
            dict(track='track-1',depth=1,volume_group=2),dict(name='Viola',depth=1,volume_group=2)])
        b=self.edit('clips',a,edits=[
            dict(action='copy',clip_id=self.rows(a,'clip')[0]['id'],track='track-4',position_seconds=3),
            dict(action='add',track='track-1',item=dict(type='wav',path=str(self.wav),position_seconds=2))])
        n=self.rows(b,'note')[1]
        target=n['values']['clip_id']
        c=self.edit('events',b,changes=[dict(id=n['id'],parameter='velocity',expect=92,value=80)],
                    insert=[dict(kind='cc',clip_id=target,channel=1,start_tick=120,controller=11,value=74),
                            dict(kind='pitch_bend',clip_id=target,channel=1,start_tick=180,value=9216)])
        d=self.edit('markers',c,edits=[dict(action='add',kind='marker',name='主歌',position_seconds=.5),
                      dict(action='add',kind='region',name='副歌 "A"',position_seconds=2,end_seconds=5)])
        job=self.root/'job.rpp'
        job.write_bytes(d.read_bytes())
        ini=prepare_profile(self.root/'profile',host,False,48000)
        script=self.root/'validate.lua'
        script.write_text(r"""
local r=reaper
local root=debug.getinfo(1,'S').source:sub(2):match('^(.*[/\\])')
local function norm(s) return s:gsub('\\','/'):lower() end
local p,path=r.EnumProjects(-1)
if r.EnumProjects(1) or r.GetPlayState()~=0 or norm(path)~=norm(root..'job.rpp')
  or norm(r.get_ini_file())~=norm(root..'profile/reaper.ini') then return end
local f=assert(io.open(root..'observed.txt','w'))
local function test()
  local function tr(i) return r.GetTrack(p,i-1) end
  assert(r.CountTracks(p)==4)
  assert(r.GetTrackSendInfo_Value(tr(1),-1,0,'P_SRCTRACK')==tr(3))
  assert(r.GetTrackColor(tr(2))==(r.ColorToNative(18,52,86)|0x1000000))
  assert(r.GetMediaTrackInfo_Value(tr(2),'I_FOLDERDEPTH')==1)
  assert(r.GetMediaTrackInfo_Value(tr(4),'I_FOLDERDEPTH')==-1)
  for i=3,4 do
    assert(r.GetSetTrackGroupMembership(tr(i),'VOLUME_LEAD',0,0)==2)
    assert(r.GetSetTrackGroupMembership(tr(i),'VOLUME_FOLLOW',0,0)==2)
  end
  local function take(i,pos)
    local item=r.GetTrackMediaItem(tr(i),0)
    assert(r.GetMediaItemInfo_Value(item,'D_POSITION')==pos)
    return r.GetActiveTake(item)
  end
  assert(not r.TakeIsMIDI(take(1,2)))
  local original=take(3,.25)
  local copy=take(4,3)
  assert(select(8,r.MIDI_GetNote(original,0))==92)
  assert(select(8,r.MIDI_GetNote(copy,0))==80)
  local _,_,_,at,typ,ch,ctl,value=r.MIDI_GetCC(copy,0)
  assert(at==120 and typ==176 and ch==0 and ctl==11 and value==74)
  local _,_,_,at,typ,ch,lsb,msb=r.MIDI_GetCC(copy,1)
  assert(at==180 and typ==224 and lsb+128*msb==9216)
  local _,region,start,stop,title=r.EnumProjectMarkers3(p,0)
  assert(not region and start==.5 and title=='主歌')
  local _,region,start,stop,title=r.EnumProjectMarkers3(p,1)
  assert(region and start==2 and stop==5 and title=='副歌 "A"')
end
local ok,err=pcall(test)
f:write(ok and 'verified' or tostring(err))
f:close()
if not r.EnumProjects(1) and r.IsProjectDirty(p)==0 then r.Main_OnCommand(40004,0) end
""",encoding='utf8')
        opts={}
        if sys.platform=='win32':
            si=subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow=0
            opts.update(startupinfo=si,creationflags=subprocess.CREATE_NO_WINDOW)
        env=dict(os.environ, APPDATA=str(ini.parent), LOCALAPPDATA=str(ini.parent),
                 TMPDIR=str(self.root), TEMP=str(self.root), TMP=str(self.root))
        subprocess.run([str(host),'-newinst','-noactivate','-nosplash','-cfgfile',str(ini),str(job),str(script)],
                       cwd=self.root,env=env,timeout=60,check=True,stdin=subprocess.DEVNULL,**opts)
        self.assertEqual((self.root/'observed.txt').read_text(encoding='utf8'),'verified')


    def test_discover_tools_and_explain_locked_items(self):
        tools=mcp_hosts.response(dict(jsonrpc='2.0',id=2,method='tools/list'))['result']['tools']
        names=[t['name'] for t in tools]
        self.assertEqual(len(names),len(set(names)))
        for k in ('create','tracks','clips','markers','events','fx','gaps','render'):
            self.assertIn('reaper_'+k,names)
        self.src.write_bytes(self.src.read_bytes().replace(b'LOOP 0',b'LOOP 1'))
        gaps=mcp('reaper_gaps',source=str(self.src))
        self.assertEqual(gaps['items'][0]['id'],'node/2')
        self.assertIn('Looped',gaps['items'][0]['reason'])
        self.assertFalse(self.rows(self.src,'clip')[0]['values']['midi_editable'])


    def test_bad_route_or_folder_cannot_silently_change_track_ownership(self):
        layout=[dict(track='track-2'),dict(track='track-1')]
        raw=self.src.read_bytes()
        for bad in (b'    AUXRECV 5 0 1 0', b'    ISBUS 2 -1', b'    ISBUS 1 1',
                    b'    ISBUS 1 2', b'    GROUP_FLAGS invalid'):
            self.src.write_bytes(raw.replace(b'    NAME',bad+b'\n    NAME',1))
            with self.assertRaises(ValueError):
                self.edit('tracks',action='layout',tracks=layout)

    def test_no_copy_of_attached_take_fx_or_unresolved_clock(self):
        raw=self.src.read_bytes()
        self.src.write_bytes(raw.replace(b'      LOOP 0',b'      LOOP 0\n      <TAKEFX\n      >'))
        with self.assertRaises(ValueError):
            self.edit('clips',edits=[dict(action='copy',clip_id='node/2',position_seconds=3)])
        self.src.write_bytes(raw.replace(b'  <TRACK',b'  <TEMPOENVEX\n    PT 0 120 1\n    PT 4 80 1\n  >\n  <TRACK',1))
        with self.assertRaises(ValueError):
            self.edit('clips',edits=[dict(action='add',track='track-2',item=midi())])
        out=self.edit('tracks',action='append',tracks=[dict(name='Bass')])
        self.assertIn(b'PT 4 80 1',out.read_bytes())

    def test_bad_track_and_clip_shapes_are_atomic(self):
        for item in ('invalid',[],dict(type='wav'),dict(type='midi',length_ticks=0)):
            with self.assertRaises(ValueError):
                self.edit('tracks',action='append',tracks=[dict(name='New',items=[item])])
        for track in ({'name':'New','volume_group':33},{'name':'New','depth':1},{'track':'track-2'}):
            with self.assertRaises(ValueError):
                self.edit('tracks',action='append',tracks=[track])
        with self.assertRaises(ValueError):
            self.edit('clips',edits=[dict(action='delete',clip_id='node/2'),
                                     dict(action='move',clip_id='node/2',position_seconds=0)])


if __name__ == '__main__':
    if '--host' in sys.argv:
        pos = sys.argv.index('--host')
        host = Path(sys.argv[pos+1]).resolve(strict=True)
        os.environ['QQ_DADDY_REAPER'] = str(host)
        del sys.argv[pos:pos+2]
    unittest.main()
