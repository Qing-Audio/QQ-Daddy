"""Schemas for editing saved REAPER projects. The CLI and MCP share the writer."""
from pathlib import Path

NUMBER = dict(type='number')
INTEGER = dict(type='integer')
TEXT = dict(type='string', maxLength=4096)
TICK = dict(type='integer', minimum=0, maximum=0x7fffffff)
TIME = dict(type='number', minimum=0, maximum=1e9)
RENDER_DELAY = dict(type='integer', minimum=0, maximum=60,
                    description='Wait in REAPER before rendering, in seconds. Normally 5 for instruments, 0 otherwise. '
                                'Increase for large sample libraries. Use 0 for immediate rendering.')


def obj(properties, *required):
    return dict(type='object', properties=properties, required=list(required), additionalProperties=False)


def array(item, limit=2048, minimum=0):
    return dict(type='array', items=item, minItems=minimum, maxItems=limit)


def choice(*values):
    return dict(type='string', enum=list(values))


MIDI = dict(kind=choice('note','cc','pitch_bend'), start_tick=TICK, channel=INTEGER,
            pitch=INTEGER, velocity=INTEGER, duration_ticks=TICK, controller=INTEGER,
            value=INTEGER, shape=INTEGER, tension=NUMBER)
ITEM = obj(dict(type=choice('midi','wav'), name=TEXT, position_seconds=TIME,
                length_ticks=TICK, ppq=INTEGER,
                events=array(obj(MIDI,'kind','start_tick','channel'),100000),
                path=TEXT, offset_seconds=TIME, length_seconds=TIME,
                fadein_seconds=TIME, fadeout_seconds=TIME), 'type')
TRACK = dict(name=TEXT, volume=NUMBER, pan=NUMBER, mute=INTEGER, solo=INTEGER, items=array(ITEM,50000))
POSITION = obj(dict(bar=dict(type='integer', minimum=1), beat=NUMBER), 'bar')
PRESET_ID = dict(type='string', minLength=6, maxLength=8192)
PARAMETERS = array(obj(dict(index=INTEGER, name=TEXT, expect=NUMBER, value=NUMBER),
                       'index', 'name', 'expect', 'value'), 128, 1)


def tools(tool, copy, change):
    source = {k: copy[k] for k in ('source', 'source_sha256')}
    specs = [
        tool('reaper_preview', 'Preview a trusted saved RPP. Check first. Render uses isolated REAPER. '
             'Choose mix, solo through buses (bus), direct post-fader track, dry audio or instrument only. '
             'Use seconds, two bar/beat positions (exclusive end), region_id or clip_id. Mix keeps accompaniment. '
             'Up to 30 s including tail. RAM handle for listen_render, compare_renders and release_render. '
             'Optional new WAV. Use name + phrase (MIDI item at zero) instead of source and source_sha256 '
             'for a standalone instrument. Use preset_id from instrument_presets for .vstpreset files '
             'or reaper_fx presets for REAPER libraries. Use track, bus or mix for JSFX. '
             'Optional changes or preset affect only the preview. '
             'For an unfamiliar plug-in, probe one trusted saved fx_id or name + phrase first. '
             'Omit mode and destination. Probe can run multiple isolated passes. It checks the requested '
             'changes on the original and tests a supplied preset separately. The preset takes audio priority. '
             'Effects need local WAV input. Read checks individually. Listen and release any returned handle.',
             dict(**source, action=choice('check','render','probe'), mode=choice('mix','bus','track','dry','instrument'),
                  track=TEXT, clip_id=TEXT, region_id=TEXT, bars=array(POSITION,2,2), start=TIME, end=TIME,
                  tail=TIME, preroll=TIME, render_delay=RENDER_DELAY, trusted=dict(type='boolean'), destination=copy['destination'],
                  name=TEXT, phrase=ITEM, bpm=NUMBER, fx_id=TEXT, changes=PARAMETERS,
                  preset_id=PRESET_ID, preset=copy['source'], preset_sha256=copy['source_sha256'],
                  timeout_seconds=dict(type='integer',minimum=5,maximum=300)), [], True),
        tool('reaper_locate', 'Resolve track/clip GUIDs after edits or convert bar and beat (both 1-based, '
             'bar 1 at second 0, fixed tempo/meter) to project seconds. Read the latest fingerprint first.',
             dict(**source, positions=array(POSITION, 4096, 1), guids=array(TEXT, 4096, 1)), list(source)),
        tool('reaper_gaps', 'Explain unsupported or locked records from a saved RPP. '
             'Read gap_count in project_summary first. Follow next_offset.',
             dict(source=copy['source'],offset=INTEGER,limit=dict(type='integer',minimum=1,maximum=100)),
             ['source']),
        tool('reaper_create', 'Create a NEW constant-tempo 4/4 RPP. Tracks need name. Item positions in seconds. '
             'MIDI requires length_ticks (default 960 PPQ), events use local ticks, channel 1..16. '
             'Notes require pitch, velocity, duration_ticks. CC requires controller, value. '
             'pitch_bend uses value 0..16383. WAV requires absolute path. No DAW.',
             dict(destination=copy['destination'], bpm=NUMBER, sample_rate=INTEGER,
                  tracks=array(obj(TRACK,'name'),1024,1)), ['destination','tracks'], True),
        tool('reaper_events', 'Read project_query first. Insert or delete MIDI notes, cc, pitch_bend and '
             'volume/pan/mute automation in a NEW sibling RPP. MIDI needs clip_id, local start_tick, channel '
             'and fields as in reaper_create. Automation needs track-N, lane, seconds, value. Delete requires '
             'full current values as expect. edit_loop_source updates ALL repetitions of an eligible loop.',
             dict(**copy, changes=array(change),
                  insert=array(obj(dict(MIDI, kind=choice('note','cc','pitch_bend','automation'),
                                        clip_id=TEXT, track=TEXT, lane=choice('volume','pan','mute'),
                                        seconds=TIME, value=NUMBER),'kind')),
                  delete=array(obj(dict(id=TEXT,expect=dict(type='object')),'id','expect')),
                  edit_loop_source=dict(type='boolean')), list(copy), True),
        tool('reaper_fx', 'Separate REAPER process. Trusted VST/VSTi/VST3/VST3i and local JSFX. Catalog accepts '
             'search, role and vendor (label hint). Use refresh after changing plug-ins or scripts. '
             'For JSFX use a unique JS: menu name or JS: followed by the Effects-relative identifier. '
             'Saved JS slots use the identifier as their name. '
             'Use presets with an exact catalog name for REAPER user/imported or factory presets. '
             'Optional preset is a local .rpl library path. Copy a returned preset_id to preview or load_preset. '
             'Other actions require source, source_sha256. Parameters and set need fx_id. '
             'Add requires track-N. Add/replace use exact catalog name. Replace/delete require fx_id '
             'and expect (old name) for a plain slot. All writes need a new sibling destination. '
             'Set changes use current normalized expect and value (0..1). save_preset exports one new RfxChain. '
             'load_preset accepts a preset_id from presets or instrument_presets (.vstpreset), '
             'or a preset path with preset_sha256. Never edits the live DAW.',
             dict(**copy, action=choice('catalog','presets','parameters','add','set','replace','delete','save_preset','load_preset'),
                  preset_id=PRESET_ID, preset=copy['source'], preset_sha256=copy['source_sha256'],
                  expect=TEXT, trusted=dict(type='boolean'),
                  search=TEXT, offset=INTEGER, limit=INTEGER, track=TEXT, name=TEXT, fx_id=TEXT,
                  role=choice('instrument','effect','all'), vendor=TEXT, refresh=dict(type='boolean'),
                  timeout_seconds=dict(type='integer',minimum=5,maximum=300),
                  changes=PARAMETERS),
             ['action','trusted'], True),
        tool('reaper_tracks', 'NEW sibling RPP. Append new named tracks with optional items as in reaper_create. '
             'Layout: give final order, include every existing track exactly once by track-N, plus any new tracks. '
             'Use depth 0 at root, 1 for children, etc. Nesting changes parent audio routing. Color #RRGGBB or '
             'default. volume_group 1..32 links faders without removing other groups. Requery all IDs.',
             dict(**copy,action=choice('append','layout'),
                  tracks=array(obj(dict(TRACK,track=TEXT,depth=INTEGER,color=TEXT,volume_group=INTEGER)),4096,1)),
             [*copy,'action','tracks'],True),
        tool('reaper_clips', 'NEW sibling RPP. Add uses track-N and item as in reaper_create. '
             'Copy/move require clip_id, position_seconds and optional target track. Copy creates an '
             'independent MIDI or WAV item. Delete by clip_id only, preserving media. All IDs from the original query.',
             dict(**copy,edits=array(obj(dict(action=choice('add','move','copy','delete'), track=TEXT,
                                              item=ITEM, clip_id=TEXT, position_seconds=TIME),'action'),2048,1)),
             [*copy,'edits'],True),
        tool('reaper_markers', 'Edit timeline markers in a NEW sibling RPP. Add requires kind, name, '
             'position_seconds and end_seconds for regions. To update/delete use exact IDs from '
             'project_query kind=marker or region. Color is #RRGGBB or default.',
             dict(**copy,edits=array(obj(dict(action=choice('add','update','delete'), id=TEXT,
                  kind=choice('marker','region'),name=TEXT,color=TEXT,position_seconds=TIME,
                  end_seconds=TIME),'action'),2048,1)), [*copy,'edits'],True),
    ]
    return {s['name']:s for s in specs}


def execute(name, args):
    import project_api
    for key in ('source','destination'):
        if key in args and (not isinstance(args[key],str) or not Path(args[key]).is_absolute()):
            raise ValueError('Choose an absolute local RPP path')
    if name=='reaper_preview':
        from reaper_preview import preview
        return dict(version=project_api.VERSION, **preview(args, ram=True))
    if name=='reaper_events' and Path(args['source']).parent.resolve()!=Path(args['destination']).parent.resolve():
        raise ValueError('Keep the new RPP beside its source to preserve relative media')
    if name=='reaper_gaps':
        if Path(args['source']).suffix.lower()!='.rpp':
            raise ValueError('Choose a saved RPP')
        return project_api.execute(dict(op='gaps',**args))
    return project_api.execute(dict(op=name.replace('reaper_', 'reaper.', 1), **args))
