"""Explicit offline FX jobs. Run a single insert in an empty, separate REAPER.
Never open the user's project in the helper. Splice back only the requested FX
chunk or the one newly created slot after a second REAPER has verified it.
"""
from functools import lru_cache
from pathlib import Path
import math
import os
import subprocess
import sys
import tempfile

from reaper_render import CACHE, executable, prepare_profile, profile_for
from reaper_layout import replace_field
from reaper_preset_library import LibraryPreset
import reaper_jsfx
from reaper_project import Document, destination, local_rpp, publish, read_project, sha, val
from mcp_mixdown import need, digest, stamp


def lua_string(s):
    need(type(s)==str and 0<len(s)<=1024 and all(ord(c)>=32 for c in s),'Expected a single name')
    return '"'+''.join('\\%03d'%c for c in s.encode('utf8'))+'"'


LUA=r"""
local R=reaper
local root=debug.getinfo(1,'S').source:sub(2):match('^(.*[/\\])')
local out=assert(io.open(root..'reply.tsv','wb'))
local function norm(p)
  p=p:gsub('\\','/')
  if package.config:sub(1,1)=='\\' then p=p:lower() end
  return p
end
local function hex(x) return (x:gsub('.',function(c) return string.format('%02x',string.byte(c)) end)) end
local function chk(v,s) if not v then error(s,0) end end
local function emit(...)
  for k=1,select('#',...) do
    if k>1 then out:write('\t') end
    local x=select(k,...)
    out:write(type(x)=='number' and string.format('%.17g',x) or x)
  end
  out:write('\n')
end
local function bind()
  local p,name=R.EnumProjects(-1)
  chk(norm(R.get_ini_file())==norm(root..'profile/reaper.ini') and norm(name)==norm(root..'slot.rpp')
      and not R.EnumProjects(1) and R.GetPlayState()==0 and R.CountTracks(p)==1,'wrong_job')
  return p,R.GetTrack(p,0)
end
local function run()
  local p,t=bind()
  emit('host',hex(R.GetAppVersion()))
  if catalog or insert then
    local matches=0
    for n=0,49999 do
      local valid,title,id=R.EnumInstalledFX(n)
      if not valid then break end
      if title:match('^VST[3i]*: ') or title:match('^JS: ') then
        if catalog then emit('fx',hex(title),hex(id)) end
        if (jsfx and title:match('^JS: ') and id==requested) or (not jsfx and title==requested) then
          matches=matches+1
        end
      end
    end
    if catalog then return end
    chk(matches==1 and R.TrackFX_GetCount(t)==0,'not_unique_in_cache')
    chk(R.TrackFX_AddByName(t,jsfx and 'JS: '..requested or requested,false,-1)==0,'cannot_load')
  end
  chk(R.TrackFX_GetCount(t)==1 and not R.TrackFX_GetOffline(t,0),'missing_or_offline')
  local success,name=R.TrackFX_GetFXName(t,0,'')
  local valid,id=R.TrackFX_GetNamedConfigParm(t,0,'fx_ident')
  if jsfx then name=id end
  chk(success and valid and #id>0 and name==requested,'identity_unconfirmed')
  -- Shell components may initialize and apply parameter writes on the main
  -- event loop. Recheck the disposable slot after each yield.
  local shell=not jsfx and id:lower():match('%.vst3<%d+')
  local function settle(seconds)
    local guid=R.TrackFX_GetFXGUID(t,0)
    coroutine.yield(seconds)
    local project,track=bind()
    chk(project==p and track==t and R.TrackFX_GetCount(t)==1 and guid==R.TrackFX_GetFXGUID(t,0)
        and not R.TrackFX_GetOffline(t,0),'slot_changed')
  end
  if shell then settle(1.5) end
  if bank then
    local file=R.TrackFX_GetUserPresetFilename(t,0)
    chk(norm(file)==norm(root..'profile/presets/'..bank),'wrong_preset_file')
    chk(R.TrackFX_SetPresetByIndex(t,0,0),'preset_not_loaded')
    local ok,title=R.TrackFX_GetPreset(t,0,'')
    chk(ok and title==selected and R.TrackFX_GetPresetIndex(t,0)==0,'wrong_preset')
  elseif preset then
    chk(R.TrackFX_SetPreset(t,0,root..'input.vstpreset'),'preset_not_loaded')
  end
  if shell and preset then settle(0.35) end
  -- A preset can change the parameter layout, e.g. the number of EQ bands.
  local count=R.TrackFX_GetNumParams(t,0)
  chk(count>0 and count<=65536,'invalid_parameter_count')
  emit('slot',hex(name),hex(id),count)
  for _,m in ipairs(updates) do
    local n=m[1]
    local found,title=R.TrackFX_GetParamName(t,0,n,'')
    chk(n<count and found and title==m[2],'stale_parameter')
    chk(math.abs(R.TrackFX_GetParamNormalized(t,0,n)-m[3])<=0.000001,'stale_value')
  end
  for _,m in ipairs(updates) do chk(R.TrackFX_SetParamNormalized(t,0,m[1],m[4]),'write_rejected') end
  if shell and #updates>0 then settle(0.35) end
  for n=0,count-1 do
    local found,title=R.TrackFX_GetParamName(t,0,n,'')
    local _,text=R.TrackFX_GetFormattedParamValue(t,0,n,'')
    local _,key=R.TrackFX_GetParamIdent(t,0,n,'')
    emit('p',n,hex(title or ''),R.TrackFX_GetParamNormalized(t,0,n),hex(text or ''),hex(key or ''))
  end
  if save then
    chk(bind()==p,'wrong_project')
    R.Main_SaveProjectEx(p,root..'result.rpp',8)
  end
end
local job=coroutine.create(run)
local function resume()
  local ok,value=coroutine.resume(job)
  if ok and coroutine.status(job)=='suspended' then
    local deadline=R.time_precise()+value
    local function tick()
      if R.time_precise()<deadline then return R.defer(tick) end
      resume()
    end
    return R.defer(tick)
  end
  if ok then emit('done') else emit('error',hex(tostring(value))) end
  out:close()
  if norm(R.get_ini_file())==norm(root..'profile/reaper.ini') and not R.EnumProjects(1)
    and R.GetPlayState()==0 and R.IsProjectDirty(0)==0 then R.Main_OnCommand(40004,0) end
end
resume()
"""


class ParameterError(ValueError):
    """The isolated host rejected the requested parameter, without a host failure."""


def unhex(s):
    return bytes.fromhex(s).decode('utf8','replace')


def slot_job(exe,action,plugin,state,changes,timeout,*,preset=None):
    jsfx = plugin.startswith('JS: ') if action=='add' else bool(state and state.split(None, 1)[0]==b'<JS')
    if jsfx and action=='add':
        plugin = reaper_jsfx.identifier(plugin[4:])
    prefix="local catalog,insert,requested,updates="+','.join([
        str(action=='catalog').lower(),str(action=='add').lower(),lua_string(plugin) if plugin else 'nil',
        '{'+','.join('{%d,%s,%.17g,%.17g}'%(n,lua_string(k),a,b) for n,k,a,b in changes)+'}'])+'\n'
    with tempfile.TemporaryDirectory(prefix='qq-daddy-slot-') as d:
        root=Path(d)
        save = action in ('add', 'probe') or bool(changes) or preset is not None
        prefix = f'local save={str(save).lower()}\n' + prefix
        prefix = f'local preset,jsfx={str(preset is not None).lower()},{str(jsfx).lower()}\n' + prefix
        ini=prepare_profile(root/'profile',exe,True,48000)
        if action=='catalog' or jsfx:
            reaper_jsfx.prepare(profile_for(exe), ini.parent, [plugin] if jsfx else None)
        if isinstance(preset, LibraryPreset):
            preset.stage(ini.parent)
            prefix = f'local bank,selected={lua_string(preset.filename)},{lua_string(preset.name)}\n' + prefix
        elif preset is not None:
            (root/'input.vstpreset').write_bytes(preset)
        seed=root/'slot.rpp'
        body=b'<REAPER_PROJECT 0.1 "7.0/x64" 0\n  <TRACK\n    NAME "QQD isolated insert"\n'
        if state:
            body+=b'    <FXCHAIN\n      SHOW 0\n      BYPASS 0 0 0\n'+state+b'      WAK 0 0\n    >\n'
        seed.write_bytes(body+b'  >\n>\n')
        script=root/'slot.lua'
        script.write_bytes((prefix+LUA).encode())
        kw={}
        if sys.platform=='win32':
            si=subprocess.STARTUPINFO()
            si.dwFlags|=subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow=0
            kw.update(startupinfo=si,creationflags=subprocess.CREATE_NO_WINDOW)
        env=dict(os.environ,TMPDIR=d,TEMP=d,TMP=d)
        for k in ('PYTHONHOME','PYTHONPATH','DYLD_LIBRARY_PATH','DYLD_INSERT_LIBRARIES'):
            env.pop(k,None)
        cmd=[str(exe),'-newinst','-cfgfile',str(ini),'-nosplash','-noactivate',str(seed),str(script)]
        try:
            completed=subprocess.run(cmd,cwd=d,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL,timeout=timeout,**kw)
        except subprocess.TimeoutExpired:
            raise ValueError('Isolated FX job timed out. Check plug-in availability and first-run dialogs in REAPER.')
        report=root/'reply.tsv'
        need(completed.returncode==0 and report.is_file() and report.stat().st_size<=24*1024**2,
             'No isolated REAPER response. Check host version and ReaScript support.')
        rows=[x.split('\t') for x in report.read_text('ascii').splitlines()]
        if rows and rows[-1][0]=='error':
            reason = unhex(rows[-1][1])[:200]
            if reason in ('stale_parameter', 'stale_value', 'write_rejected'):
                raise ParameterError('REAPER FX: '+reason)
            raise ValueError('REAPER FX: '+reason)
        need(len(rows)>1 and rows[-1]==['done'] and rows[0][0]=='host','Incomplete REAPER response')
        result=dict(reaper=unhex(rows[0][1]),live_host=False)
        if action=='catalog':
            result['plugins']=[dict(name=unhex(n),identifier=unhex(i)) for tag,n,i in rows[1:-1] if tag=='fx']
            return result,None
        need(rows[1][0]=='slot' and len(rows)==int(rows[1][3])+3,'Incomplete slot response')
        result.update(name=unhex(rows[1][1]),identifier=unhex(rows[1][2]),parameters=[])
        for tag,n,k,v,display,key in rows[2:-1]:
            need(tag=='p' and int(n)==len(result['parameters']) and math.isfinite(float(v)),'Invalid parameter response')
            result['parameters'].append(dict(index=int(n),name=unhex(k),normalized=float(v),display=unhex(display),ident=unhex(key)))
        need(result['name']==plugin,'FX name mismatch')
        saved=None
        if save:
            saved=Document(read_project(root/'result.rpp'))
            need(len(saved.fx)==1 and saved.idx.rows['track-1/fx0'].values['name']==plugin,'Saved FX mismatch')
        return result,saved


def slot_state(doc,rid):
    need(rid in doc.fx,'Choose a VST or JSFX slot in query kind=fx')
    r=doc.idx.rows[rid]
    chain,a,z,b=doc.fx[rid]
    need(r.values.get('offline')==0 and b.name in (b'VST', b'JS') and not b.children,
         'Choose an online VST or JSFX slot without nested data')
    if b.name==b'JS':
        reaper_jsfx.identifier(r.values['name'])
    return b''.join(doc.lines[b.start:b.end+1])


@lru_cache(maxsize=1)
def _catalog(exe, fingerprint, timeout):
    """Cache enumeration only. Adding an instrument always rechecks the exact name."""
    info, _ = slot_job(exe, 'catalog', None, None, [], timeout)
    rows = []
    for fx in info['plugins']:
        kind, _, label = fx['name'].partition(': ')
        vendor = '' if kind=='JS' else label.partition(' (')[2].partition(')')[0]
        rows.append(dict(fx, vendor=vendor, format=kind.rstrip('i'),
                         role='instrument' if kind.endswith('i') else 'effect'))
    return dict(info, plugins=rows)


def inventory(exe, timeout):
    profile = profile_for(exe)
    paths = [exe, profile/'reaper.ini', profile/'reaper-jsfx.ini', *(profile/name for name in CACHE)]
    fingerprint = tuple((p, stamp(p)) for p in paths if p.is_file() and not p.is_symlink())
    return _catalog(exe, fingerprint, timeout)


def catalog_entry(info, name):
    matches = [r for r in info['plugins'] if r['name'] == name or
               (r['format'] == 'JS' and name in (r['identifier'], 'JS: '+r['identifier']))]
    need(len(matches) == 1, 'Use one exact catalog name or JSFX identifier')
    return matches[0]


def catalog(exe, q, timeout):
    need(q.get('role', 'all') in ('instrument', 'effect', 'all'), 'Choose instrument, effect or all')
    vendor = q.get('vendor', '')
    need(isinstance(vendor, str) and type(q.get('refresh', False)) is bool, 'Invalid catalog filter')
    if q.get('refresh'):
        _catalog.cache_clear()
    info = inventory(exe, timeout)
    if q.get('action') == 'presets':
        from reaper_preset_library import query
        entry = catalog_entry(info, q.get('name'))
        bank = query(exe, entry['name'], entry['identifier'], q.get('preset'))
        if entry['format'] == 'JS' and bank['origin'] == 'profile':
            aliases = [r for r in info['plugins'] if r['format'] == 'JS' and
                       reaper_jsfx.preset_filename(r['identifier']).casefold() == bank['file_name'].casefold()]
            need(len(aliases) == 1, 'Multiple JSFX share this preset file. Choose an explicit RPL library.')
        return listing(dict(bank, live_host=False), q, 'presets')
    return listing(info, q, 'plugins')


def listing(info,q,key):
    name=q.get('search','')
    need(isinstance(name,str) and len(name)<=256,'Invalid search text')
    offset=val(q.get('offset',0),0,100000,True)
    limit=val(q.get('limit',40),1,200,True)
    rows=info[key]
    found=[r for r in rows if (name.casefold() in r['name'].casefold() or
           (r.get('format') == 'JS' and name.casefold() in r['identifier'].casefold()))
           and q.get('role','all') in ('all',r.get('role'))
           and q.get('vendor','').casefold() in r.get('vendor','').casefold()]
    return dict(info,**{key:found[offset:offset+limit]},total=len(rows),matched=len(found),
                next_offset=offset+limit if offset+limit<len(found) else None)


def plain_slot(doc,rid,expect):
    need(isinstance(rid,str) and rid in doc.fx,'Use a current FX ID')
    row=doc.idx.rows[rid]
    need(row.values['name']==expect,'FX slot name changed. Query again.')
    chain,a,z,fx=doc.fx[rid]
    slots=[v for v in doc.fx.values() if v[0] is chain]
    need(len(slots)==len(chain.fields[b'BYPASS'])==len(chain.children) and
         all(v[3] is c and c.name in (b'VST',b'JS',b'AU',b'CLAP') for v,c in zip(slots,chain.children)),
         'Only plain FX chains without parameter envelopes, links or containers can be rearranged')
    need(not any(k.startswith((b'PARM',b'PLINK',b'PARALLEL',b'PROGRAMENV')) for k in chain.fields),
         'Keep linked, automated or parallel FX in REAPER')
    return chain,a,z,fx


def delete_slot(doc,rid,source,dest,signature):
    chain,a,z,_=doc.fx[rid]
    row=doc.idx.rows[rid]
    patches=[(a,z+1,b'')]
    for field,base in ((b'LASTSEL',0),(b'SHOW',1)):
        for i in chain.fields.get(field,[]):
            selected=int(doc.lines[i].split()[1])
            if selected>=row.values['slot']+base and selected>0:
                patches.append((i,i+1,replace_field(doc.lines[i],1,selected-1)))
    raw=doc.patch(patches)
    check=Document(raw)
    def remaining(d,skip=None):
        return [(d.idx.rows[k].track,b''.join(d.lines[b:e+1]))
                for k,(_,b,e,_) in d.fx.items() if k!=skip]
    need(remaining(check)==remaining(doc,rid),'Unexpected change in remaining FX')
    return dict(source_sha256=signature,result=dict(**publish(dest,raw,source,signature),
                removed=rid,name=row.values['name'],verified=True,requery_ids=True,live_host=False))


def parameter_changes(edits):
    need(isinstance(edits,list) and 1<=len(edits)<=128,'Expected 1..128 parameters')
    changes = []
    for x in edits:
        need(isinstance(x,dict) and set(x)=={'index','name','expect','value'},'Check parameter fields')
        changes.append((val(x['index'],0,65535,True),x['name'],val(x['expect'],0,1),val(x['value'],0,1)))
    need(len({x[0] for x in changes})==len(changes),'Repeated parameter')
    return changes


def execute(q):
    action=q.get('action')
    read={'offset','limit','search'}
    src={'source','source_sha256'}
    extra={'catalog':read|{'role','vendor','refresh'},'parameters':read|src|{'fx_id'},'add':src|{'track','name','destination'},
           'presets':read|{'name','preset','refresh'},
           'delete':src|{'fx_id','destination','expect'},
           'replace':src|{'fx_id','destination','expect','name'},
           'set':src|{'fx_id','changes','destination'},
           'save_preset':src|{'fx_id','destination'},
           'load_preset':src|{'fx_id','destination','preset_id','preset','preset_sha256'}}
    need(action in extra and q.keys()<=extra[action]|{'op','action','trusted','timeout_seconds'},
         'Choose a supported saved FX operation with documented fields')
    need(q.get('trusted') is True,'Confirm trusted plug-ins and project before starting an isolated REAPER job')
    timeout=val(q.get('timeout_seconds',45),5,300,True)
    exe=executable()
    need(exe or action in ('delete','replace','save_preset'),'REAPER not found. Use a local installation or QQ_DADDY_REAPER.')
    if action in ('catalog','presets'):
        return catalog(exe,q,timeout)
    source=local_rpp(q.get('source'))
    raw=read_project(source)
    signature=sha(raw)
    need(q.get('source_sha256')==signature,'Read the current RPP first')
    doc=Document(raw)
    rid=q.get('fx_id')
    if action=='save_preset':
        from reaper_presets import save
        state = slot_state(doc, rid)
        return save(q, source, signature, doc.idx.rows[rid].values['name'], state)
    if action!='parameters':
        dest=destination(q.get('destination'))
        need(dest.parent==source.parent,'Keep FX copies beside their source to preserve relative paths')
    if action in ('delete','replace'):
        _,start,last,_=plain_slot(doc,rid,q.get('expect'))
        if action=='delete':
            return delete_slot(doc,rid,source,dest,signature)
        need(exe,'Install REAPER to load the replacement plug-in')
        need(doc.idx.rows[rid].values.get('offline')==0,'Check offline FX before replacing')
    state=None
    changes=[]
    preset=None
    if action in ('add','replace'):
        name=q.get('name')
        need(isinstance(name,str) and name.startswith(('VST: ','VSTi: ','VST3: ','VST3i: ','JS: ')),'Use the exact catalog name')
    if action=='add':
        track=q.get('track')
        need(track in doc.track_ids,'Select track-N from query')
        t=doc.track_ids[track]
        chains=t.find(b'FXCHAIN')
        need(len(chains)<=1 and not any(g['id']==track and 'FX' in g['reason'] for g in doc.idx.gaps),
             'Check FX chain structure')
        n=sum(r.track==track and r.kind=='fx' for r in doc.idx.rows.values())
        rid=track+'/fx'+str(n)
    elif action!='replace':
        state=slot_state(doc,rid)
        name=doc.idx.rows[rid].values['name']
        if action=='set':
            changes=parameter_changes(q.get('changes'))
        if action=='load_preset':
            from reaper_presets import load
            plain_slot(doc,rid,name)
            state,preset=load(q,name,state)
    if action in ('add', 'replace') and name.startswith('JS: '):
        entry = catalog_entry(inventory(exe, timeout), name)
        name = 'JS: '+entry['identifier']
    before,saved=slot_job(exe,'add' if action=='replace' else action,name,state,changes,timeout,preset=preset)
    name=before['name']
    if action=='parameters':
        need(digest(source)==signature,'Source changed during query')
        return listing(dict(before,source_sha256=signature,fx_id=rid),q,'parameters')
    generated=slot_state(saved,'track-1/fx0') if saved else state
    if action=='replace':
        # Keep the slot's bypass state. Discard only the old plug-in and its private metadata.
        _,a,z,_=saved.fx['track-1/fx0']
        start,stop=start+1,last+1
        new=b''.join(saved.lines[a+1:z+1])
    elif action=='add':
        chain,a,z,b=saved.fx['track-1/fx0']
        if chains:
            start=stop=chains[0].end
            new=b''.join(saved.lines[a:z+1])
        else:
            start=stop=next((c.start for c in t.children if c.name==b'ITEM'),t.end)
            new=b''.join(saved.lines[chain.start:chain.end+1])
    else:
        _,_,_,fx=doc.fx[rid]
        start,stop=fx.start,fx.end+1
        new=generated
    edits=[(start,stop,new.replace(b'\r\n',b'\n').replace(b'\n',doc.nl))]
    if isinstance(preset, LibraryPreset):
        edits.append(preset.name_edit(doc, rid))
    output=doc.patch(edits)
    check=Document(output)
    state=slot_state(check,rid)
    need(state.splitlines()==generated.splitlines(),'FX splice did not survive readback')
    if action=='replace':
        need(check.idx.rows[rid].values['bypass']==doc.idx.rows[rid].values['bypass'],'FX bypass changed')
    for key in doc.fx:
        if key!=rid:need(doc.idx.rows[key].values==check.idx.rows[key].values,'Another FX changed')
    after,_=slot_job(exe,'parameters',name,state,[],timeout)
    need(before['identifier']==after['identifier'] and len(before['parameters'])==len(after['parameters']),
         'Plug-in identity changed on reload')
    checked=[]
    if action=='load_preset':
        for old,new_param in zip(before['parameters'], after['parameters']):
            need(old['name']==new_param['name'] and abs(old['normalized']-new_param['normalized'])<1e-5,
                 'Exposed parameter did not survive preset reload')
    for i,label,old,value in changes:
        for data in (before,after):
            p=data['parameters'][i]
            need(p['name']==label and abs(p['normalized']-value)<1e-5,
                 'Parameter quantized or not retained on reload. No copy delivered.')
        checked.append(after['parameters'][i])
    details = dict(preset_name=preset.name) if isinstance(preset, LibraryPreset) else {}
    return dict(source_sha256=signature,result=dict(**publish(dest,output,source,signature),**details,fx_id=rid,
                name=name,identifier=after['identifier'],reaper=after['reaper'],live_host=False,
                isolated_slot_reloaded=True,parameters_verified=checked))
