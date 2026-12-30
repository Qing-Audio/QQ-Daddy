"""Shared strict MCP/CLI schemas. Independent operations never address a DAW."""
import instrument_api as api
import instrument_lab as lab
import mcp_render as mr
from mcp_projects import tool,TEXT,PATH
from native_events import need

BOOL={'type':'boolean'}
FILTER=dict(query=TEXT,exact=BOOL,plugin=TEXT,vendor=TEXT,cid=mr.CID,**mr.PAGE)
SOURCE=dict(**mr.SOURCE,cid=mr.CID)
MODULE=dict(cid=mr.CID,plugin_path=PATH)
IDENT=dict(type='string',minLength=6,maxLength=8192)
PID=mr.number(0,4294967295,'integer')
from instrument_stream import MAX_SECONDS,MAX_CC
CC=dict(time=mr.number(0,MAX_SECONDS),controller=mr.number(0,119,'integer'),
        value=mr.number(0,127,'integer'),channel=mr.number(1,16,'integer'))
NOTE=dict(pitch=mr.number(0,127,'integer'),velocity=mr.number(1,127,'integer'),
          start=mr.number(0,MAX_SECONDS),duration=mr.number(.001,MAX_SECONDS),channel=mr.number(1,16,'integer'))
CHANGE=dict(id=PID,name=TEXT,unit=dict(type='string',minLength=0,maxLength=256),value=mr.number(0,1),before=mr.number(0,1))
TOOLS={t['name']:t for t in [
    tool('instrument_discover','Start here. Inventory local VST3 instruments without loading them. Optional source: saved CPR/NPR or vstpreset. For live use live_instrument_discover.',
         dict(**FILTER,source=PATH),[]),
    tool('instrument_probe','Probe a trusted installed instrument by CID in its own process. Reports public programs, parameter counts and default_id for a fresh state.',MODULE,['cid']),
    tool('instrument_presets','Search .vstpreset and FM8 .nfm8 by query, vendor, plugin, category, library, exact or directory. '
         'Defaults to instruments. Use role=effect or all for FX files. Include public VST3 programs with programs=true and cid. '
         'Copy preset_id verbatim. For REAPER verify reaper_name with the host catalog.',
         dict(**FILTER,library=TEXT,category=TEXT,directory=PATH,programs=BOOL,plugin_path=PATH,
              role=dict(type='string',enum=['instrument','effect','all']),
              origin=dict(type='string',enum=['system','factory','user','custom','program'])),[]),
    tool('instrument_load','Load preset_id or default_id in isolation. Capture, reopen and verify before saving a NEW .vstpreset. To replace an existing instance in a NEW CPR/NPR supply target, target_track_id and target_sha256. Does not touch a live host.',
         dict(preset_id=IDENT,destination=PATH,target=PATH,target_track_id=TEXT,target_sha256=SOURCE['source_sha256'],plugin_path=PATH),['preset_id','destination'],True),
    tool('saved_instrument_parameters','Enumerate a trusted saved instrument. Use name, exact, id and all=true. Values and steps use VST3 normalized space. Rediscover after loading.',
         dict(source=PATH,track_id=TEXT,name=TEXT,exact=BOOL,id=PID,all=BOOL,plugin_path=PATH,**mr.PAGE),['source','track_id']),
    tool('set_saved_instrument_parameters','Edit a copy. Copy offline id, name, unit and before from saved_instrument_parameters. Never pass a live tag/index. Verify by reopening.',
         dict(**SOURCE,changes=mr.sequence(mr.obj(CHANGE,list(CHANGE)),512),plugin_path=PATH,destination=PATH),[*SOURCE,'changes','destination'],True),
    tool('instrument_audition','Render a saved instrument in isolation into memory. Does not write MIDI to the running DAW. Choose seconds for the whole phrase, no retrigger. Either notes and optional cc [{time,controller,value,channel}] in seconds, channels 1..16, or from_track=true and track_start seconds for saved CPR/NPR notes and CC. 256 MiB RAM limit per handle. For long renders use CLI instrument.audition. Compare the same MIDI across patches via compare_renders, listen_render, release_render. Optional new WAV destination.',
         dict(**SOURCE,notes=mr.sequence(mr.obj(NOTE,['pitch','velocity','start','duration']),100000),
              cc=mr.sequence(mr.obj(CC,['time','controller','value']),MAX_CC),from_track=BOOL,track_start=mr.number(0,864000),
              changes=mr.sequence(mr.obj(CHANGE,list(CHANGE)),128),seconds=mr.number(.05,MAX_SECONDS),preroll=mr.number(0,10),bpm=mr.number(1,1000),plugin_path=PATH,destination=PATH),[*SOURCE,'seconds'],True)
]}

def invoke(name,q,ram=True):
    mr.validate(q,TOOLS[name]['inputSchema'])
    if name in ('instrument_audition','saved_instrument_parameters','set_saved_instrument_parameters'):
        path=lab.cat.local(q['source'])
        _,(instrument,_)=api.source_state(path,q['track_id'])
        info=lab.cat.select(lab.cat.inventory(),instrument['cid'],q.get('plugin_path'))
        q=dict(q,plugin_path=info['plugin_path'])
        if q.get('destination'):
            out=lab.Path(q['destination'])
            need(out.is_absolute() and not out.as_posix().startswith('//') and not out.is_symlink(),'Expected a new local output')
    if name=='instrument_audition':return lab.audition(q,ram)
    if name in ('saved_instrument_parameters','set_saved_instrument_parameters'):
        op='instrument.parameters' if name=='saved_instrument_parameters' else 'instrument.set'
        return api.execute(dict(op=op,**q))
    return {'instrument_probe':lab.probe_info,'instrument_discover':lab.discover,
            'instrument_presets':lab.presets,'instrument_load':lab.open_preset}[name](q)
