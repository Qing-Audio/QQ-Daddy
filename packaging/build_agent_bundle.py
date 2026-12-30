"""Build each edition's Agent ZIP from its CLI, guide and bundled three-note fixture."""
import argparse
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import wave
import zipfile

from edition_docs import AGENT_BUNDLE_FILENAME, AGENT_GUIDE_FILENAME, agent_guide

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "App"))
from product_edition import FULL, LITE

INDEX = "Agent接口索引.json"
SAMPLE = "试听示例.wav"


def fixture():
    data = io.BytesIO()
    with wave.open(data, "wb") as out:
        out.setparams((2, 2, 48000, 0, "NONE", ""))
        buf = bytearray()
        for i in range(48000):
            n = round(4096 * math.sin(math.tau * 440 * i / 48000))
            buf.extend(struct.pack("<hh", n, n))
        out.writeframes(buf)
    return data.getvalue()


def invoke(cli, option, payload, *extra):
    reply = subprocess.run([str(cli), option, *extra], input=payload, capture_output=True,
                           check=True, timeout=30)
    return reply.stdout


def catalog(cli, edition):
    requests = [
        dict(id=1, method="initialize", params=dict(protocolVersion="2025-06-18",
             capabilities={}, clientInfo=dict(name="QQ-Daddy-guide", version=edition.version))),
        dict(method="notifications/initialized"),
        dict(id=2, method="tools/list"),
        dict(id=3, method="tools/call", params=dict(name="list_hosts", arguments={})),
        dict(id=4, method="tools/call", params=dict(name="project_formats", arguments={})),
    ]
    data = b"".join((json.dumps(dict(req, jsonrpc="2.0")) + "\n").encode() for req in requests)
    answers = [json.loads(line) for line in invoke(cli, "--daw-mcp", data).splitlines()]
    if [row["id"] for row in answers] != [1, 2, 3, 4]:
        raise ValueError("Incomplete MCP handshake")
    hello, listing, hosts, formats = [row["result"] for row in answers]
    tools = listing["tools"]
    instrument = json.loads(invoke(cli, "--project-api", b'{"op":"instrument.help"}', "-"))
    if hello["serverInfo"]["version"] != edition.version or instrument["version"] != edition.version:
        raise ValueError("The CLI, product and guide versions must match")
    names = {item["name"] for item in tools}
    if len(names) != len(tools) or not {"render_sources", "listen_render", "release_render"} <= names:
        raise ValueError("Unexpected MCP tool catalog")
    return dict(product=edition.name, version=edition.version,
                purpose="默认后台离线 CLI。新建 CPR 和处理已保存工程不需要 MCP 或 MIDI 端口。实时 MCP 属于试用功能。",
                guide=AGENT_GUIDE_FILENAME,
                cli=dict(program=cli.name, args=["--project-api", "-"],
                         input="一个 UTF-8 JSON 对象，含 op。完整用法见指南。",
                         read_example={"op": "query", "source": "Melody.cpr", "kind": "note"},
                         instrument_help=instrument, edition_has_stems=edition.has_stems),
                mcp=dict(program=cli.name, args=["--daw-mcp"], transport="stdio",
                         scope="本版接口清单，工具存在不代表宿主已经联机。只在用户要求联机时连接实际工程。",
                         hosts=hosts["structuredContent"]["hosts"], formats=formats["structuredContent"]["formats"],
                         tool_count=len(tools), tools=tools),
                examples=dict(source_file=SAMPLE, frames=48000, expected_peak_dbfs=-18.06,
                              expected_rms_dbfs=-21.07, note_file="Melody.cpr", expected_pitches=[60, 64, 67]))


LOGIC_APP = 'QQ Daddy Logic.pyz'
LOGIC_CREATE = '新建Logic工程.json'
LOGIC_LICENSE = 'Logic-THIRD-PARTY.txt'


def logic_app(index):
    # Same implementation and schemas as the full CLI, with a stdlib-only stdio entry.
    app = HERE.parent / 'App'
    data = io.BytesIO()
    names = {'project_formats','project_summary','project_query','project_apply_copy',
             'logic_import','logic_create','logic_edit_notes'}
    tools = [x.copy() for x in index['mcp']['tools'] if x['name'] in names]
    if len(tools)!=len(names):raise ValueError('Missing Logic tools')
    for tool in tools:
        if tool['name']=='project_summary':
            tool['description']='Read a saved native .logicx summary or fingerprint a .dawproject for import.'
        elif tool['name']=='project_query':
            tool['description']='Read saved .logicx tracks, regions, notes, tempo, audio_region, cc and pitch_bend in 960 PPQ, program and meter on supported d109 and 94-byte d009 layouts or read-only au metadata. Mixed events are read-only.'
    index['logic_portable'] = dict(program=LOGIC_APP,requires="Python 3.10+",args=['--daw-mcp'],
                                   tools=sorted(names),scope="Logic offline only, DAWproject hash and import")
    with zipfile.ZipFile(data,'w') as archive:
        def add(name,b):
            item = zipfile.ZipInfo(name)
            item.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(item,b)
        add('__main__.py',(HERE/'logic_portable.py').read_bytes())
        add('tools.json',json.dumps(dict(version=index['version'],tools=tools)).encode())
        for file in ['logic_project.py','logic_import.py','logic_reader.py','logic_au.py','logic_controls.py','logic_audit.py','logic_target.py','logic_media.py','logic_rate.py',LOGIC_LICENSE]:
            add(file,(app/file).read_bytes())
        for pkg,folder in [('logicx','data'),('daw2logic','fixtures')]:
            paths = list((app/pkg).glob('*.py'))+list((app/pkg/folder).rglob('*'))
            for p in sorted(paths):
                if p.is_file():add(p.relative_to(app).as_posix(),p.read_bytes())
    return data.getvalue()


def logic_example():
    return json.dumps(dict(op="logic.create",destination="<请填写一个不存在的 .logicx 绝对路径>",bpm=100,
                      tracks=[dict(name="Piano",notes=[dict(pitch=p,velocity=90,start_tick=i*960,duration_ticks=720)
                              for i,p in enumerate([60,64,67])])]),ensure_ascii=False,indent=2).encode('utf8')


def drum_machine_example(index):
    """A standalone file exercise, deliberately outside the live MCP and project-api lists."""
    guide = '05-Cubase 14 Drum Machine.md'
    script = 'drum_machine14.py'
    layout = 'drum_machine14.layout.gz'
    source = (HERE/script).read_bytes()
    data = (HERE/layout).read_bytes()
    if ("LAYOUT_SHA256 = '" + sha256(data).hexdigest() + "'").encode() not in source:
        raise ValueError('Drum Machine layout does not match the Agent exercise')
    # SMF 0, channel 10, alternating source notes 36 / 64 at 480 PPQ.
    track = bytearray.fromhex('00ff510307a12000ff580404021808')
    for i in range(16):
        pitch = 36 if i % 2 == 0 else 64
        track.extend((0 if i==0 else 60, 0x99, pitch, 80+i, 60, 0x89, pitch, 0))
    track.extend(bytes.fromhex('00ff2f00'))
    midi = struct.pack('>4sIHHH4sI',b'MThd',6,0,1,480,b'MTrk',len(track)) + track
    config = dict(bpm=120, bars=1, notes=[], pads=[
        dict(key=36,file='DrumDemo/Audio/36 Tone.wav'),
        dict(key=38,from_key=64,file='DrumDemo/Audio/38 Tone.wav')])
    index['drum_machine_14'] = dict(
        guide=guide, script=script, layout=layout, mode='experimental_offline_example',
        demo='python drum_machine14.py demo --out DrumDemo',
        verify='python drum_machine14.py verify DrumDemo',
        build='python drum_machine14.py build kit.json --out NewKit',
        midi='python drum_machine14.py build drum-map.json --midi drum-hits.mid --out DrumMidi',
        requires='Windows or macOS and Python 3.10+. Importing .mid also requires the matching QQ Daddy CLI.',
        cli_for_midi_only=['summary','query'], requires_mcp=False, requires_live_host=False,
        template='Cubase 14.0.41.374, Drum Machine 1.0.20, one instance, RIF2',
        media='stereo PCM24 WAV 48000 Hz, 44-byte header, MIDI keys 36..51 including 36',
        output=['Drum Machine.cpr','Audio/','kit.json','verified.json'],
        overwrite=False, supports_existing_projects=False, preview='independent, muted',
        host_open_verified=False, host_playback_verified=False)
    return {guide:(HERE.parent/'Manuals'/guide).read_bytes(),script:source,layout:data,
            'drum-hits.mid':midi,'drum-map.json':json.dumps(config,ensure_ascii=False,indent=2).encode('utf8')}


def tempo_example(index):
    guide='06-Cubase 全曲对拍.md'
    script='cpr_tempo.py'
    example=HERE/'tempo-demo'
    index['tempo_alignment']=dict(
        guide=guide,script=script,default='offline_cli',preserve_audio_absolute_seconds=True,
        cli_ops=['summary','query','analyze_tempo','set_tempo_map'],audio_kind='audio',
        compatibility_helper_only=['1.5.4','1.5.5'],mcp_offline=['project_analyze_tempo','project_set_tempo_map'],
        commands=['python cpr_tempo.py inspect TempoDemo.cpr',
                  'python cpr_tempo.py analyze tempo-click.wav --out proposal.json',
                  'python cpr_tempo.py align TempoDemo.cpr --map tempo-map.json --out TempoDemo-aligned.cpr',
                  'python cpr_tempo.py verify TempoDemo.cpr TempoDemo-aligned.cpr'],
        expected=dict(checked_events=4,moved_count=0,positions_verified=True),
        caveat='Review beat anchors first. CLI set_tempo_map requires explicit preserve_audio_absolute_seconds=true. '
               'Event positions, beat alignment and DAW playback are separate checks.')
    files={guide:(HERE.parent/'Manuals'/guide).read_bytes(),script:(HERE/script).read_bytes(),
           'tempo_analysis.py':(HERE.parent/'App/tempo_analysis.py').read_bytes()}
    for name in ('TempoDemo.cpr','tempo-click.wav','tempo-map.json'):
        files[name]=(example/name).read_bytes()
    return files


CUBASE_EDITS = '07-Cubase AudioWarp 对轨与 VariAudio 修音.md'


def cubase_edits_guide(index):
    """Document a workflow, never advertise custom CPR edits as callable tools."""
    index['cubase_audio_edits'] = dict(
        guide=CUBASE_EDITS, guide_revision='2026-12-18',
        first_step='read_saved_events', inventory=index['saved_project_workflow']['guide'],
        exercise=dict(command='python saved_cpr.py "TempoDemo.cpr" --out "Check01"',
                      requires='Python 3.10+ and matching QQ Daddy CLI', report='Check01/inventory-*.json',
                      track='Pulses', occurrence=2, expected_event_id='t3/e1', expected_start_tick=4980,
                      verifies='event identity only'),
        routes=dict(tempo_grid=index['tempo_alignment']['guide'], uniform_offset='check event start',
                    local_timing='Cubase Sample Editor / AudioWarp / Free Warp',
                    pitch='Cubase Sample Editor / VariAudio / Edit VariAudio'),
        native_warp_and_pitch=dict(public_cli_writer=False, live_mcp='not_verified',
                                   custom_scripts_included=False, host_reference='Cubase Pro 14',
                                   fallback='Report target, proposed change and unverified steps.'),
        positions_verified_scope='checked event starts only',
        verify_separately=['saved file readback', 'Cubase save and reopen', 'matched audio A/B'])
    return {CUBASE_EDITS: (HERE.parent/'Manuals'/CUBASE_EDITS).read_bytes()}


def check_cubase_links(entries, index):
    topic = index['cubase_audio_edits']['guide']
    link = '(' + topic.replace(' ', '%20') + ')'
    for page in ('00-先读我.md', AGENT_GUIDE_FILENAME, index['saved_project_workflow']['guide'],
                 index['tempo_alignment']['guide']):
        if link not in entries[page].decode('utf8'):
            raise ValueError(f'{page} must link to {topic}')
    text = entries[topic].decode('utf8')
    for term in (index['cubase_audio_edits']['exercise']['command'], 'Free Warp', 'Edit VariAudio',
                 'positions_verified', 'SrpS', 'ErpS'):
        if term not in text:
            raise ValueError(f'Missing Cubase exercise or verification note: {term}')


def build(cli, lite):
    edition = LITE if lite else FULL
    kit = HERE / "agent-kits" / ("lite" if lite else "full") / AGENT_BUNDLE_FILENAME
    index = catalog(cli, edition)
    guide = agent_guide(lite, edition.name, edition.version)
    if INDEX not in guide or SAMPLE not in guide or ("stems.split" in guide) != edition.has_stems:
        raise ValueError("Missing example or incorrect edition")
    with zipfile.ZipFile(kit) as archive:
        if archive.testzip():
            raise ValueError("Invalid sample archive")
        keep = {name: archive.read(name) for name in archive.namelist()
                if name not in (INDEX, SAMPLE, AGENT_GUIDE_FILENAME, LOGIC_APP, LOGIC_CREATE, LOGIC_LICENSE)}
    if not {"Melody.cpr", "读取音符.json", "request.json"} <= keep.keys():
        raise ValueError("Missing CPR fixture")
    portable = logic_app(index)
    index['create_from_scratch'] = dict(start='00-先读我.md', script='create_and_verify.py', score='score.json',
        command='python create_and_verify.py score.json Demo.cpr', outputs=['.cpr', '.npr', '.logicx', '.flp'],
        requires=dict(flp='QQ Daddy CLI', cpr='QQ Daddy CLI', npr='QQ Daddy CLI', logicx='bundled QQ Daddy Logic.pyz'),
        example=dict(bpm=100, tracks_with_notes=2, notes=5, verified=True))
    troubleshooting = '03-Cubase 离线音源与效果器.md'
    existing = '04-已有工程离线操作.md'
    index['clip_history'] = dict(
        since='1.5.38', guide=existing, operations=['arrange_tracks', 'rename_tracks'],
        report='result.media_check', policy='preserve_saved_references',
        counts=['processed_clips', 'commands', 'embedded_paths'], use_sibling_copy=True,
        does_not_verify=['media_files', 'host_playback'], unsupported='stop_without_output')
    index['track_registry'] = dict(
        since='1.5.39', guide=existing, operation='arrange_tracks', when='adding_tracks',
        report='result.registry_check', fields=['existing','added','total','auxiliary','references_verified'],
        unsupported='stop_without_output', does_not_verify=['media_files','host_playback'])
    index['new_audio_mixer'] = dict(
        since='1.5.40', guide=existing, operation='arrange_tracks', when='adding_audio_tracks',
        report='result.mixer_check', fields=['tracks','unity_value','unity_source','fader_db',
        'input_bus','output_bus','saved_fields_verified','host_verified'],
        check_after_host_save=['channel_level','input_source','output_destination','sidechains'])
    index['saved_project_workflow'] = dict(
        guide=existing, default='offline_cli', entry='python saved_cpr.py "Mix.cpr" --out "Inventory01"',
        cli_read=['summary', 'track_tree', 'query', 'gaps'], cli_copy=['apply', 'rename_tracks', 'add_cc', 'arrange_tracks'],
        sample='python saved_cpr.py --demo --out "Exercise01"',
        scripts=dict(inventory='saved_cpr.py', preview='preview_cpr.py', simulation_only='routing_lab.py'),
        preview=dict(transport='local_stdio_optional', live_host=False, point='before_fader',
                     tools='render_sources render_chain render_parameters render_segment listen_render compare_renders release_render'.split(),
                     optional_static_model=dict(section='3.1',helper='preview_cpr.py',
                        flags=['--levels','--post-equal-power','--compare-layouts','--input-trim-db','--sum'],
                        layouts=['mono','stereo_balance'],pan_law='equal_power',project_pan_law_verified=False,
                        max_tracks=8, max_sum_seconds=8, accepted_envelope='linear in source frames',
                        limits='No live host, automation, external sidechains, groups or mix bus. Inspect each member.'),
                     persistent_changes=False),
        cached='Read-only CLI pages only. No media or audio cache.',
        not_general_cli_features=['move existing insert', 'add arbitrary slot to a saved project',
                                  'complete routing or post-fader/group/master bounce', 'automatic DSP cache invalidation'])
    index['default_workflow'] = dict(transport='cli', offline=True, requires_daw=False, requires_mcp=False,
        requires_midi_port=False, new_cpr='create_project', edit_copy=['summary','query','apply','query'],
        live_mcp='experimental; ask for a live connection only for an explicit live task')
    index['instrument_workflow'] = dict(script='audition_instrument.py', saved_check='check_instrument.py',
        guide=troubleshooting, default='cli', cli_saved=['instrument.list','instrument.parameters','instrument.set','instrument.parameters','instrument.audition'],
        cli_presets=['instrument.discover','instrument.probe','instrument.presets','instrument.load','instrument.parameters','instrument.audition'],
        mcp_offline='instrument_discover instrument_probe instrument_presets instrument_load saved_instrument_parameters set_saved_instrument_parameters instrument_audition compare_renders listen_render release_render'.split(),
        live='live_instrument_discover instrument_parameters set_instrument_parameter load_live_instrument_program'.split(),
        scopes='Offline ParamID and live tag/index are distinct. Live programs require a verifiable public selector.')
    index['instrument_workflow']['continuous_preview'] = dict(
        op='instrument.audition', helper='check_instrument.py', seconds='Pick the full phrase including release in one call',
        explicit='notes plus optional cc [{time,controller,value,channel}]. Seconds, channels 1..16. CC requires VST3 mapping.',
        saved='from_track=true, optional track_start in seconds, CPR/NPR. Omit notes, cc, bpm.',
        check=['continuous_instance','frames','cc_points','cc_by_controller','warnings','metrics'],
        scope='Independent instrument. Inspect sound, not just counts. Use CLI destination for long WAVs.')
    if edition.has_stems:
        index['stem_formats']=dict(ops=['stems.split','drums.split'],inputs=['wav','wave','mp3'],
            output_format=['auto','wav','mp3'],default='auto',attachment='drums.attach requires wav')
    index['instrument_workflow']['offline'] = index['instrument_workflow']['mcp_offline']
    index['transfer'] = dict(steps=['transfer_formats','transfer_inspect','transfer_project'],verify='Read warnings and check the file in its destination DAW.')
    index['transfer']['acep_dawproject'] = dict(bake_fades=False, rendered='Set bake_fades=true to print clip fades once into the WAVs. Do not add them again. Inspect result.dawproject_fades.events in seconds.', editable='Default clip fade metadata depends on the receiving DAW. Confirm in Studio One.')
    index['transfer']['pro_tools'] = dict(profile='12.5', live=False, ptx_input='ptx_inspect', ptx_output=True, ptx_profile='2024.10.2', ptx_experimental=True, ptx_files=['Project.ptx','Audio Files'], ptx_in_place=False, ptx_editable_fades='acep', ptx_volume_changes='printed_audio', ptx_plugins=False,
        sources=['acep','wav'],format='aaf',print_file='Project.aaf',edit_file='Editable.aaf',
        reverse=['acep','cpr','npr','xml','flp','rpp','dawproject','logicx'],host_open_verified=False,
        note='Check aaf_audio for ACE. Pan pairs L/R. Open one AAF per session. See 02-Pro Tools AAF.md')
    live = '01-Ableton Live 首次连接.md'
    index['ableton_first_run'] = dict(guide=live, read_only_check='live_check.py',
        qq_daddy=dict(script='AbletonMCP',port=9877,verify=['host_status','list_channels']),
        producer_pal=dict(separate=True,url='http://localhost:3350/mcp',
            verify=['tools/list','ppal-connect','ppal-read-live-set'],install='https://producer-pal.org/installation/codex-cli'))
    mix_guide='10-Cubase 二次缩混与验收.md'
    mix_tools=[t['name'] for t in index['mcp']['tools'] if t['name'].startswith('cubase_mixdown_')]
    if len(mix_tools)!=6 or 'cubase_mixdown_native' not in mix_tools or mix_guide not in guide:
        raise ValueError('Missing mixdown tools or guide')
    import mixdown_adapter as stereo
    driver_path='Cubase MIDI Remote/'+stereo.MODEL+'/'+stereo.NAME
    index['cubase_mixdown']=dict(guide=mix_guide,script='cubase_mixdown.py',tools=mix_tools,
        cli=['mixdown.preflight','mixdown.verify'],first='cubase_mixdown_preflight',
        demo='python cubase_mixdown.py --cli "<CLI>" demo',
        native_export='Experimental visible Cubase 14 session only. No headless export. Check preset, adapter, output, locators, preview and empty collapsed queue.',
        isolated=dict(tool='cubase_mixdown_native',actions=next(t['inputSchema']['properties']['action']['enum'] for t in index['mcp']['tools'] if t['name']=='cubase_mixdown_native'),
            single_steps=['check','launch','prepare_single','review_single','submit_single','collect'],
            queue_view_recovery=dict(check_argv=['--mixdown-queue-status'],restore_argv=['--mixdown-restore-queue','<token>'],
                preconditions='Permission plus known empty queue. Windows Alt and Mac Option must be released. No headless operation.',
                check_fields=['temporary_queue_view'],launch_fields=['temporary_queue_view','empty_queue_confirmed'],
                restoration='after the isolated Cubase process exits, not on collect or cancel'),
            single_constraints='Sole Stereo Out / 48 kHz PCM_24 stereo WAV / reviewed visible preset / empty collapsed queue',
            optional_dedicated_driver=driver_path,exclusive_midi_buses=list(stereo.PORTS),
            dedicated_install='Only by user choice while closed. Does not replace the standard driver. Check with adapter=dedicated.',
            working_folder='Use saved_bus.mixdown_directory. Never guess from a relocated CPR.',
            check_first=True,headless=False,requires_user_approval=True,
            manual_branch='open_dialog only: no click or submission. Verify a manual file offline.',
            review_only_while='opening',collect_only_while='submitted or single-command invocation_unknown',
            export_limit=1,do_not_retry=['dialog_unknown','invocation_unknown'],
            preset='Single output / Locators / project name in Mixdown / interleaved / no post action / no queue',
            saved_last_insert='required_last_insert',saved_bus_is_live_proof=False),
        cancel_scope='local tracking only',offline_mix_bus=False,
        evidence='Windows Cubase 14.0.41 standard CB and isolated adapter, prepared Mandarin UI. Native Stereo Out matched manual lossless WAV, 264000 frames. Dedicated MX installation, complex buses and macOS DAW pending.')
    history_guide='09-直接读取插件历史曲线.md'
    history_tools=[t['name'] for t in index['mcp']['tools'] if t['name'].startswith('plugin_history_')]
    if len(history_tools)!=9 or history_guide not in guide:
        raise ValueError('Missing native plugin history tools or guide')
    if not any(t['name']=='plugin_display' for t in index['mcp']['tools']):
        raise ValueError('Missing plugin_display')
    index['plugin_display']=dict(guide=history_guide, tool='plugin_display', example_script='display_preview.py',
        history=dict(intent='history',native=dict(provider='super',instance='<32 hex characters>')),
        effect=dict(intent='effect',preview=dict(source='<absolute file>',source_sha256='<render_sources SHA256>',
            track_id='<target ID>',chain='saved',slot=2,cid='<render_chain CID>',start=4,seconds=3,at=2.5)),
        prefer_history='Both explicit targets and authorization for an independent reproduction required.',
        states=['discovered','authorized','readable','history_available'],
        check='Inspect route, availability and origin. Null means unknown. Release every returned render handle.')
    index['plugin_display']['troubleshooting'] = dict(section='首次读取排查',
        list_args={'provider':'super'}, reasons=['no_instances','hidden','no_history','no_display','expired','pending','busy'],
        missing='Do not substitute zero, another instance or an offline replay for a live measurement.')
    index['plugin_history']=dict(guide=history_guide, tools=history_tools, first='plugin_history_list',
        providers=['chainscope','super','db5035','bridge','live'],
        platforms=['Windows','macOS'], mac_rack='Requires companion read-only provider. On host_readonly_helper_missing use individual plug-ins and verify instance IDs.',
        example=dict(name='plugin_history_read',arguments=dict(provider='super',instance='<full instance ID>',from_ago=0,to_ago=2)),
        evidence='Windows isolated plug-ins. macOS native helpers and isolated DB-5035. Host rack simulated.',
        rules='Prefer shared data. Check identity. Never replay automatically or substitute offline screenshots for actual history.')
    display_guide='08-效果器原生界面与试听.md'
    if 'render_display' not in {t['name'] for t in index['mcp']['tools']} or display_guide not in guide:
        raise ValueError('Missing display tool or matching guide')
    index['effect_display']=dict(guide=display_guide, script='display_preview.py', platform='Windows and macOS', platforms=['Windows','macOS'], live_host=False,
        workflow=['render_sources','render_chain','render_display','listen_render','release_render'],
        optional=['render_parameters','compare_renders'], requires='matching local CLI + trusted local stereo VST3',
        limits='0.1-8 s, up to 2 s preroll. Pixel differences alone are not a measurement.',
        invalid='Check display.status, audio_fallback, same_instance_audio and per-frame validity.')
    aaf_guide='## Pro Tools 12.5 '+guide.split('## Pro Tools 12.5 ',1)[1].split('\n## ',1)[0]
    start = guide.index('### 先选最短路径')
    end = guide.index('### 第一次操作 Ableton Live', start)
    bank_guide='11-Cubase 12 实时乐器参数.md'
    bank_script='cubase12_read.py'
    if index['cli']['instrument_help'].get('cubase_12',{}).get('profile')!='cubase_mapped':
        raise ValueError('Use a matching CLI with selected instrument diagnostics')
    index['cubase_12']=dict(
        guide=bank_guide, helper=bank_script, read_only_example='python cubase12_read.py',
        scope='selected instrument mapped bank only', profile='cubase_mapped',
        default_for_saved_projects='offline CLI, no ports', transport='--project-api -',
        check=dict(op='instrument.live.status',host='Cubase'),
        read=dict(op='instrument.live.parameters',host='Cubase',offset=0),
        write='instrument.live.set', before_write='Confirm the real control independently. Re-read target, name, index and normalized value. Check Write is off.',
        never_infer='mapped index, direct tag and offline ParamID are different namespaces',
        verification_scope='mapped_value_only', persistence='Save in Cubase and independently verify the saved file.',
        validation='A user confirmed the bundled 1.5.12 handshake on Windows with Cubase 12.0.70. There was no selected instrument. Actual parameter edits and macOS remain unverified.')
    rip_guide = '12-Cubase 就地渲染.md'
    index['cubase_render_in_place'] = dict(
        guide=rip_guide, scope='selected events in Cubase', default='saved project inventory',
        first='saved_cpr.py', offline_read=['summary', 'track_tree', 'query', 'gaps'],
        native_execution='Cubase foreground, verify selected events and processing before rendering',
        mode_readback=False, mode_write=False, live_event_selection_verified=False, tools=[],
        processing=[
            dict(name='Dry', inserts='transferred', pan='transferred', master_fx=False),
            dict(name='Channel Settings', inserts='printed', pan='transferred', master_fx=False),
            dict(name='Complete Signal Path', inserts='printed', pan='printed', master_fx=False),
            dict(name='Complete Signal Path + Master FX', inserts='printed', pan='printed', master_fx=True)],
        evidence='Windows Cubase Pro 14.0.41, stereo event, insert, L50 and Stereo Out insert. Mac and other versions unverified.',
        warning='Disk preferences, selected mixer channel and offline preview cannot confirm live render settings or event selection.')
    cpr_topic = '13-Cubase 离线改名与 CC.md'
    quick = 'cpr_quickstart.py'
    offline_tools = ['project_track_tree','project_rename_tracks','project_add_cc']
    if not set(offline_tools) <= {t['name'] for t in index['mcp']['tools']}:
        raise ValueError("Missing saved-project tools in the matching CLI")
    index['cubase_offline_edits'] = dict(
        guide=cpr_topic, script=quick, live_host=False, requires_midi_port=False,
        read_only='python cpr_quickstart.py --source "Project.cpr"',
        demo='python cpr_quickstart.py --demo "NewExercise"',
        expected=dict(verified=True, renamed=1, notes=1, cc=5, source_unchanged=True, host_playback_verified=False),
        rename=['track_tree','rename_tracks','track_tree'], update=['query','apply','query'],
        add=['query','add_cc','query'], new='create_project',
        units=dict(create_project='start in seconds',add_cc='absolute start_tick, 480 PPQ'),
        supported='Recognized CPR/NPR tracks and unshared, nonempty musical-time Parts only.',
        mcp_offline=offline_tools)
    index['native_markers'] = dict(
        guide='04-已有工程离线操作.md',cli_only=['edit_markers'],
        query=['marker','arranger_section','arranger_chain'],
        point_edits=['add','update','delete'], required=['track_id','source_sha256','destination','source','changes'],
        guard='Use track_tree for track_id. For update/delete include marker_id, expect_start_tick and expect_name. Point markers only. Never overwrite the source.',
        create_project='One root marker track and one root arranger track on the 14 seed. No playback order writing.',
        validation='File readback of a Cubase 12 user sample and synthetic CPR/NPR. Verify again in the host.')
    part_topic = '14-Cubase MIDI 片段与诊断.md'
    part_tools = ['project_midi_parts','project_edit_midi_parts','project_diagnose','project_restore_midi_cc']
    if not set(part_tools) <= {t['name'] for t in index['mcp']['tools']}:
        raise ValueError('Missing MIDI Part or aggregate diagnostic tool')
    index['midi_parts'] = dict(
        guide=part_topic, script='cpr_parts.py', live_host=False, requires_midi_port=False,
        cli=['midi_parts','edit_midi_parts','midi_parts','query'], mcp_offline=part_tools,
        actions=['create','insert','copy','move'], ppq=480, unit='absolute project ticks',
        read_only='python cpr_parts.py --source "Project.cpr"',
        demo='python cpr_parts.py --demo "NewFolder"',
        expected=dict(verified=True,parts=2,notes=4,cc=4,starts=[0,1920],host_playback_verified=False),
        restore=dict(op='restore_midi_cc', script='cpr_restore_cc.py', mcp='project_restore_midi_cc',
            demo='python cpr_restore_cc.py --demo "NewFolder"', actions=['check','save'],
            required=['source','source_sha256','reference','reference_sha256','targets'],
            pair=['track_id','reference_track_id','expect_name'], restore_channels=False,
            save_only='destination', track_output_changed=False, output_modes=['fixed','any','unknown'],
            expected_demo=dict(verified=True,added_cc=1,note_channels_changed=1,output_check='fixed_override'),
            modes=dict(strict='Default: one Part per track. No target CC.',
                       missing_only='Explicit opt-in: merge only missing CC across independent Parts. Keep existing points.'),
            merge_demo='python cpr_restore_cc.py --demo-merge "NewFolder"',
            merge_expected=dict(existing_cc=2,matching_cc=1,target_only_cc=1,added_cc=3,
                                total_cc=5,changed_parts=2,repeat_check='nothing_missing'),
            merge_check='python cpr_restore_cc.py --target "Target.cpr" --reference "Reference.cpr" --missing-only --pair t2=t4',
            part_selection='Replace --pair with --part t2/e1=t4/e0 for one exact Part pair. Repeat --part as needed.',
            optional_part_pair=dict(parts=[dict(part_id='t2/e1',reference_part_id='t4/e0')]),
            decisions=dict(ready='Review counts and scope before save. Script requires --check-id and --save-as.',
                           nothing_missing='Do not write.',conflict='Stop. Inspect conflicts and conflict_examples on each track.'),
            stop='Require uniquely matching notes. No linked, overlapping or ambiguous parts. Inspect output_review_tracks. Guide 14 sections 5-6.'),
        diagnostics=dict(op='diagnose_project',script='project_check.py',
            example='python project_check.py --source "A.cpr" --compare-to "B.dawproject" --report "New.json"',
            scope='aggregate_counts_only',older_cli='summary_only',automatic_upload=False))
    import song_bundle
    saved_topic='16-REAPER 渲染与 Cubase Pattern.md'
    saved_tools=['project_summary','project_query','project_apply_copy','reaper_gaps','reaper_create',
                 'reaper_tracks','reaper_clips','reaper_markers','reaper_events','reaper_fx',
                 'reaper_locate','reaper_preview']
    if not set(saved_tools+['reaper_render'])<={t['name'] for t in index['mcp']['tools']}:
        raise ValueError('Use a matching CLI with saved RPP editing and render support')
    reaper_guide='20-REAPER实时控制.md'
    live_tools=['host_status','reaper_live_setup','reaper_live_read','reaper_live_set',
                'reaper_live_add_fx','reaper_live_undo','reaper_live_close']
    live_host=next((h for h in index['mcp']['hosts'] if h['host']=='REAPER'),None)
    if not live_host or not set(live_tools)<=set(live_host['tools']):
        raise ValueError('Use the same edition CLI with REAPER Live support')
    index['reaper_live']=dict(guide=reaper_guide,host='REAPER',tools=live_tools,
        protocol='opt-in local Lua action',live_host=True,automatic_save=False,requires_live_action=True,
        first='host_status',views=['tracks','transport','catalog','fx','parameters'],
        guard='Latest page, same session. Targets expire after 90 s. No automatic retries.',
        scope='Active project. Saved RPP edits and saved master render stay separate.')
    index['reaper_edit']=dict(guide=saved_topic,entry='C / D / E',script='reaper_quickstart.py',
        cli=['reaper.create','summary','query','gaps','apply','reaper.events','reaper.fx',
             'reaper.tracks','reaper.clips','reaper.markers','reaper.locate','reaper.preview'],
        mcp_saved=saved_tools,
        demo='python reaper_quickstart.py --cli "path/to/QQ Daddy CLI" --demo "NewFolder"',
        kinds=['track','clip','note','cc','pitch_bend','automation_lane','automation','fx','marker','region'],
        units=dict(midi='per-clip source ticks, channel 1..16',volume='linear',pan='-1..1',automation='project seconds'),
        fx_actions=['catalog','presets','parameters','add','set','replace','delete','save_preset','load_preset'],
        host_required_for=['reaper.fx','reaper.render','reaper.preview render','reaper.preview probe'],
        fx_without_host=['delete','save_preset'],preview_actions=['check','render','probe'],
        preview_modes=['dry','instrument','track','bus','mix'],
        live_host=False,private_settings=False,always_new_copy=True)
    index['reaper_render']=dict(guide=saved_topic,cli='reaper.render',mcp='reaper_render',
        actions=['check','render'],source='saved local .rpp',requires_installed_host=True,
        live_host=False,output='new PCM_24 stereo WAV',range_unit='seconds',
        extension_block=dict(optional=True,accepted=['empty','osara_peakwatcher_default','omitted','native'],
            scope='Classify extension data by content. Unknown records use installed extensions first, then an isolated fallback.',
            compare_extensions='Optional second pass. Check extension_comparison, warnings and omitted_extensions.'),
        render_requires=['source','destination','source_sha256','trusted'],verify=['rendered','verification.file_verified','verification.frames'])
    index['cubase_patterns']=dict(guide=saved_topic,cli=['summary','query','midi_parts','diagnose_project'],
        kind='pattern',steps_decoded=False,ppq=480,read_only=True,loss_count='patterns_skipped',
        recovery='Convert Pattern events to MIDI parts in a separate Cubase copy. Save and re-read.')
    live_guide='18-Ableton Live 编排离线处理.md'
    index['live_arrangement']=dict(guide=live_guide,script='live_arrangement_check.py',
        cli=['summary','query','apply','gaps','als.notes','als.markers','als.preview','transfer'],
        scope='saved arrangement only',host_verified=False,template='als_template',preview_limit_seconds=30)
    logic_guide='19-Logic原生工程读取与复测.md'
    index['logic_readback']=dict(guide=logic_guide,script='logic_recheck.py',
        reader=LOGIC_APP,read_only_revision='d109',timebase=960,
        extended_d009=dict(since='1.5.45',track_record_bytes=94,read_only=True),
        source_review=dict(since='1.5.46',option='logic_review',requires='verified source facts and source_sha256',
                           ops=['transfer','logic.verify_transfer'],desktop_only=True,formats=['cpr','npr'],
                           fields=['initial_bpm','region_mutes','non_media_positions'],default='stop if unresolved'),
        inspection_only=dict(since='1.5.47',blocks_transfer=['unresolved_fe','pending_prefix_count'],
                             review_cannot_override=True,region_fields=['placement_position','unresolved_prefix_type']),
        logic_clock=dict(units_per_second=[2000,2400],require_full_map=True),
        supplementary=dict(targets=['cpr','npr'],partial=True,local_only='Logic附加记录.json',
                           counters=['score_chord','note_attachment','framed_fe','other_0x51'],written_to_target=False),queries=['note','cc','program','pitch_bend','meter','region','audio_region','au'],
        summary_checks=['parse_status','transfer_ready','gap_count','logic_arrangement','logic_diagnostics','warnings'],
        transfer_cli_only=['cpr','npr'],native_roundtrip=['note','cc','pitch_bend'],controls_only_tracks=True,
        mixed_events_editable=False,track_lookup='query kind=track by arrange_row or track_id, not name alone',
        confirmed_folders=dict(option='logic_stacks',since='1.5.44',ops=['transfer','logic.verify_transfer'],
            formats=['cpr','npr'],desktop_cli_only=True,fields=['source_sha256','ranges'],
            ranges='Confirmed 1-based header_row and inclusive last_row. Never infer membership.',
            review='logic_transfer.host_review',routing=False,default='flat placeholders'),
        audio_copy=dict(since='1.5.54',formats=['cpr','npr'],scope='supported Logic arrangements',
                        evidence='logic_transfer.audio_copy',method='soxr_vhq_float32',preserve='original, event start, both trim boundaries'),
        reference_copy=dict(op='logic.reference_copy',since='1.5.54',desktop_cli_only=True,
                            requires=['source','source_sha256','format','output_dir'],optional=['logic_review'],
                            explicit_review_only=True,transfer_complete=False,guide=logic_guide),
        verify_existing=dict(op='logic.verify_transfer',fields=['source','target','source_sha256','target_sha256','logic_stacks','logic_review','reference_only','host_receipt'],
                             read_only=True,requires='supported d109 or 94-byte d009 and an existing CPR/NPR',desktop='1.5.37+',
                             kit='--logic PATH --previous JSON --target CPR_OR_NPR --cli CLI --out OUT',
                             legacy_target_cli='1.5.32+',guide=logic_guide,
                             extended_since='1.5.41',legacy_reads=['summary','query','midi_parts'],
                             checks=['track_names_match','midi_parts','midi_part_mute_verified','midi_part_events_verified',
                                     'pcm_verified','pcm','audio_geometry_match','tempo_match','meter_match','different_rows','folder_layout_verified','host_review'],
                             exclusions=['plugin_restore','stack_hierarchy','subtick_residual','track_automation','host_playback']),
        compare_prior='logic_recheck.py --logic PATH --previous JSON --out OUT',
        transfer_scope='logic_transfer.counts and partial_reasons for d109 and supported 94-byte d009 to CPR/NPR',host_open_verified=False,automatic_au_transfer=False)
    exchange_guide='17-工程迁徙与实时控制.md'
    index['cross_daw']=dict(guide=exchange_guide,script='daw_recheck.py',report='Feedback.json',default='offline transfer to new folder',
        reaper=dict(controls=['cc7','pitch_bend'],peers=['cpr','npr','mid','dawproject'],simple_automation_peer='dawproject'),
        logic='Supported Logic arrangements to CPR/NPR. Stepped tempo and meter on eligible exports. CPR/NPR to Logic and back retains supported notes, 7-bit CC and 14-bit bends including separate lanes. File readback only.',
        song='Host template required. Include Media for WAV imports. Portable SONG tool is notes-only for migration.',
        studio_live=dict(hosts=['Studio One','Fender Studio Pro'],tools=['host_status','studio_transport','studio_channel'],
                         protocol='Mackie Control',verification='simulated feedback only',max_channels=8,requires_user_confirmation=True))
    extras = {**song_bundle.entries(index),
              reaper_guide:(HERE.parent/'Manuals'/reaper_guide).read_bytes(),
              exchange_guide:(HERE.parent/'Manuals'/exchange_guide).read_bytes(),
              logic_guide:(HERE.parent/'Manuals'/logic_guide).read_bytes(),
              'logic_recheck.py':(HERE/'logic_recheck.py').read_bytes(),
              live_guide:(HERE.parent/'Manuals'/live_guide).read_bytes(),
              'live_arrangement_check.py':(HERE/'live_arrangement_check.py').read_bytes(),
              'daw_recheck.py':(HERE/'daw_recheck.py').read_bytes(),
              'reaper_quickstart.py':(HERE/'reaper_quickstart.py').read_bytes(),
              **{name:(HERE.parent/'Manuals'/name).read_bytes() for name in
                 ('Agent-跨DAW工程编辑.md','DAW-MCP-接入说明.md') if name in keep},
              saved_topic:(HERE.parent/'Manuals'/saved_topic).read_bytes(),part_topic:(HERE.parent/'Manuals'/part_topic).read_bytes(),
              'cpr_parts.py':(HERE/'cpr_parts.py').read_bytes(),
              'cpr_restore_cc.py':(HERE/'cpr_restore_cc.py').read_bytes(),
              'project_check.py':(HERE/'project_check.py').read_bytes(),
              cpr_topic:(HERE.parent/'Manuals'/cpr_topic).read_bytes(), quick:(HERE/quick).read_bytes(),
              driver_path: stereo.template().encode('utf8'),
              'Cubase MIDI Remote/Steinberg-MIT.txt': (HERE.parent/'App/instrument_host/Steinberg-MIT.txt').read_bytes(),
              rip_guide: (HERE.parent/'Manuals'/rip_guide).read_bytes(),
              bank_guide: (HERE.parent/'Manuals'/bank_guide).read_bytes(),
              bank_script: (HERE/bank_script).read_bytes(),
              mix_guide: (HERE.parent/'Manuals'/mix_guide).read_bytes(),
              'cubase_mixdown.py': (HERE/'cubase_mixdown.py').read_bytes(),
              history_guide: (HERE.parent/'Manuals'/history_guide).read_bytes(),
              'display_preview.py': (HERE/'display_preview.py').read_bytes(),
              display_guide: (HERE.parent/'Manuals'/display_guide).read_bytes(),
              **drum_machine_example(index), **tempo_example(index), **cubase_edits_guide(index),
              troubleshooting: (HERE.parent/'Manuals'/troubleshooting).read_bytes(),
              existing: (HERE.parent/'Manuals'/existing).read_bytes(),
              **{name: (HERE/name).read_bytes() for name in ('saved_cpr.py','preview_cpr.py','routing_lab.py')},
              'check_instrument.py': (HERE/'check_instrument.py').read_bytes(),
              'PTXFormatWriter-LICENSE.txt':(HERE.parent/'App/ptxformatwriter/LICENSE.txt').read_bytes(), '02-Pro Tools AAF.md':aaf_guide.encode('utf8'),live: (HERE.parent/'Manuals'/live).read_bytes(),
              'live_check.py': (HERE/'live_check.py').read_bytes(),
              'audition_instrument.py': (HERE/'audition_instrument.py').read_bytes(),
              '00-先读我.md': ('# ' + edition.name + ' ' + edition.version + ' · 开始使用\n\n' +
              '这份 ZIP 帮你把音乐人的要求变成能交付、能复查的工程。默认用 QQ Daddy 离线 CLI，实时 MCP 仅供试用。下表列出每种任务的第一步和验收方法。\n\n' +
              '长音和 CC 试听先读《03-Cubase 离线音源与效果器.md》。按整句选秒数。已有音符和 CC 用 check_instrument.py --from-track 配合 --seconds，一次渲染后分段听。\n\n' +
              ('拆分分轨先查 stems.models，所有模型默认跟随 WAV 或 MP3 输入。要回填鼓轨请指定 output_format 为 wav。\n\n' if edition.has_stems else '') +
              guide[start:end] + '## 其他任务\n\n' +
              '要把 ACE 交给 Pro Tools 或从 Pro Tools 转出音频，请读《02-Pro Tools AAF.md》。用 ptx_inspect 检查原生 PTX 音频剪辑和缺失素材。可从含音频的工程新建 PTX，交付 Project.ptx 和 Audio Files。Pro Tools 12.5 打开待验，ACEP / WAV 也可生成 AAF 备用。\n\n'
              '## 要操作正在运行的 Ableton Live？\n\n先读 [01-Ableton Live 首次连接.md](01-Ableton%20Live%20首次连接.md)。'
              '请主动告诉音乐人需要自行安装和启用的组件。用 QQ Daddy 查看轨道或调音量要先启用 AbletonMCP（9877）。'
              '在 Live 里加载 VST3、写入 MIDI 可另装 Producer Pal（3350），需要 Max for Live。两条连接分别查验。'
              '可运行 live_check.py 做只读检查。离线读取 .als 不需要安装这两项。\n' +
              '\n其他任务及完整接口说明请读 [' + AGENT_GUIDE_FILENAME + '](' + AGENT_GUIDE_FILENAME.replace(' ', '%20') + ')。\n').encode('utf8'),
              'create_and_verify.py': (HERE/'create_and_verify.py').read_bytes(),
              'score.json': (HERE/'score.json').read_bytes()}
    import tempfile
    score=json.loads(extras['score.json'])
    request=dict(op='fl.create',bpm=score['bpm'],tracks=[
        dict(name=t['name'],notes=[dict(pitch=n['pitch'],velocity=n['velocity'],start_tick=round(960*n['beat']),
            duration_ticks=round(960*n['length'])) for n in t['notes']]) for t in score['tracks']])
    index['fl_studio']=dict(mcp='fl_create',cli='fl.create',ppq=960,seconds='create_project',
                            transfer='flp',example='FL Studio/Melody.flp',keep_wav=True,host_open_verified=False)
    with tempfile.TemporaryDirectory(prefix='qd-fl-') as folder:
        path=Path(folder)/'Melody.flp'
        result=json.loads(invoke(cli,'--project-api',json.dumps(dict(request,destination=str(path))).encode(),'-'))['result']
        if result['notes']!=5 or result['source_sha256']!=sha256(path.read_bytes()).hexdigest():
            raise ValueError('FLP verification failed')
        for name in [path.name,*result['media']]:
            extras['FL Studio/'+name]=path.with_name(name).read_bytes()
    extras['新建FL工程.json']=json.dumps(dict(request,destination='D:/Music/New.flp'),ensure_ascii=False,indent=2).encode()
    for name in list(keep):
        if name.startswith('FL Studio/'):keep.pop(name)
    for name in extras:
        keep.pop(name, None)
    entries = {**extras, AGENT_GUIDE_FILENAME: guide.encode("utf8"),
               INDEX: json.dumps(index, ensure_ascii=False, indent=2).encode("utf8"),
               **keep, SAMPLE: fixture(), LOGIC_APP: portable, LOGIC_CREATE: logic_example(),
               LOGIC_LICENSE: (HERE.parent/'App'/LOGIC_LICENSE).read_bytes()}
    # Keep daily editing instructions in both shipped entry points. Full regression
    # of a writer is documented separately in packaging/cpr_npr_regression.md.
    for page in ('00-先读我.md', AGENT_GUIDE_FILENAME, existing):
        daily = entries[page].decode('utf8')
        if not all(key in daily for key in ('保留原件', '回读', '副本', '拒写', '意外', '无需')):
            raise ValueError('Missing everyday CPR / NPR workflow in ' + page)
    for page in ('00-先读我.md', AGENT_GUIDE_FILENAME, existing, cpr_topic):
        if not all(key in entries[page] for key in (b'registry_check', b'mixer_check')):
            raise ValueError('Missing track registry guidance in ' + page)
    for page in ('00-先读我.md',AGENT_GUIDE_FILENAME):
        if not all(term in entries[page].decode('utf8') for term in
                   (saved_topic.replace(' ','%20'),'reaper.render','reaper_render','EXTENSIONS','OSARA','kind=pattern','patterns_skipped')):
            raise ValueError('Missing saved native project instructions in '+page)
        if '('+logic_guide+')' not in entries[page].decode('utf8'):
            raise ValueError('Missing Logic readback guide in '+page)
        if '('+exchange_guide+')' not in entries[page].decode('utf8'):
            raise ValueError('Missing migration and live control guide in '+page)
        if '(15-Studio%20One%20原生工程.md)' not in entries[page].decode('utf8'):
            raise ValueError('Missing native SONG entry point in '+page)
    for page in ('00-先读我.md', AGENT_GUIDE_FILENAME, troubleshooting, existing, cpr_topic):
        if '('+part_topic.replace(' ','%20')+')' not in entries[page].decode('utf8'):
            raise ValueError('Missing MIDI Part guide in '+page)
    for page in ('00-先读我.md', AGENT_GUIDE_FILENAME, part_topic):
        if not all(item in entries[page].decode('utf8') for item in ('--demo-merge','--missing-only','mode=missing_only')):
            raise ValueError('Missing partial controller recovery instructions in '+page)
    for name in ('cpr_parts.py','project_check.py','cpr_restore_cc.py','restore_midi_cc','project_restore_midi_cc','midi_parts','edit_midi_parts','diagnose_project'):
        if name not in entries[part_topic].decode('utf8'):
            raise ValueError('Missing Part or diagnostic example in '+part_topic)
    check_cubase_links(entries, index)
    for page in ('00-先读我.md', AGENT_GUIDE_FILENAME, troubleshooting, existing):
        if '('+cpr_topic.replace(' ','%20')+')' not in entries[page].decode('utf8'):
            raise ValueError('Missing offline editing guide in '+page)
    if quick not in entries[cpr_topic].decode('utf8'):
        raise ValueError('Missing offline quick start')
    for page in ('00-先读我.md', AGENT_GUIDE_FILENAME, troubleshooting):
        if '('+bank_guide.replace(' ','%20')+')' not in entries[page].decode('utf8'):
            raise ValueError('Missing Cubase 12 link in '+page)
    if bank_script not in entries[bank_guide].decode('utf8'):
        raise ValueError('Missing selected instrument helper')
    for page in ('00-先读我.md', AGENT_GUIDE_FILENAME, existing):
        if '('+mix_guide.replace(' ','%20')+')' not in entries[page].decode('utf8'):
            raise ValueError('Missing mixdown link in '+page)
    for page in ('00-先读我.md', AGENT_GUIDE_FILENAME, existing, CUBASE_EDITS, mix_guide):
        if '(' + rip_guide.replace(' ', '%20') + ')' not in entries[page].decode('utf8'):
            raise ValueError('Missing Cubase Render in Place link in ' + page)
    for mode in index['cubase_render_in_place']['processing']:
        if mode['name'] not in entries[rip_guide].decode('utf8'):
            raise ValueError('Missing Cubase processing option ' + mode['name'])
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        # Some clients read archives sequentially. Put the task chooser ahead of demos.
        for name in ['00-先读我.md', *(key for key in entries if key != '00-先读我.md')]:
            raw = entries[name]
            item = zipfile.ZipInfo(name)
            item.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(item, raw)
    raw = buf.getvalue()
    return kit, raw


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=["full", "lite"])
    parser.add_argument("cli", type=Path, help="Corresponding built QQ Daddy CLI.exe")
    args = parser.parse_args()
    kit, raw = build(args.cli.resolve(strict=True), args.edition == "lite")
    if kit.read_bytes() != raw:
        kit.write_bytes(raw)
    print(kit, sha256(raw).hexdigest())
