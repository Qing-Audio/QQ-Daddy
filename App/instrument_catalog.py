"""Local VST3 inventory and versioned preset locators. Listing never opens a DAW."""
import base64
import hashlib
import json
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

from native_events import need
from plugin_state import parse_preset, cid, MAX_STATE
import fm8_voice

# Local adapters return a VST3 component for one registered CID. Never import
# executable code from a user preset directory or guess a type by its label.
FILE_ADAPTERS={'.nfm8': fm8_voice}
VOICE_ADAPTERS={a.CID:a for a in FILE_ADAPTERS.values()}

def norm(s):
    return ' '.join(unicodedata.normalize('NFKC',s or '').casefold().split())

def local(p):
    p=Path(p).expanduser()
    need(p.is_absolute() and not p.as_posix().startswith('//'),'Expected an absolute local path')
    p=p.resolve(strict=True)
    need(not p.as_posix().startswith('//'),'Network locations are not supported')
    return p

def _module_info(path):
    # The VST3 SDK writes trailing commas, including after the final array entry.
    # Skip complete JSON strings so names, escaped quotes and vendor text stay exact.
    with path.open('rb') as f:
        raw=f.read(8388609)
    if len(raw)>8388608:raise ValueError('Oversize VST3 metadata')
    text=raw.decode('utf-8-sig')
    try:return json.loads(text)
    except json.JSONDecodeError:pass
    i=start=0
    pieces=[]
    while i<len(text):
        if text[i]=='"':
            _,i=json.decoder.scanstring(text,i+1)
            continue
        if text[i]==',':
            j=i+1
            while j<len(text) and text[j] in ' \t\r\n':j+=1
            if j<len(text) and text[j] in '}]':
                pieces.append(text[start:i])
                start=i+1
        i+=1
    return json.loads(''.join(pieces)+text[start:])

def is_instrument(row):
    category = norm(row.get('category'))
    return 'instrument' in category or 'synth' in category


def _reaper_classes(modules):
    """Read class IDs from an existing REAPER scan, without opening the host."""
    from reaper_render import executable, profile_for
    exe = executable()
    if not exe:
        return
    profile = profile_for(exe)
    try:
        files = [profile/name for name in ('reaper-vstplugins64.ini', 'reaper-vstplugins.ini')]
        cache = next((f for f in files if f.is_file() and not f.is_symlink()), None)
        if not cache:
            return
        stamp = cache.stat()
        if stamp.st_size > 64*1024**2:
            return
        with cache.open('rb') as stream:
            data = stream.read(stamp.st_size + 1)
        if len(data) != stamp.st_size or cache.stat().st_mtime_ns != stamp.st_mtime_ns:
            return
    except OSError:
        return
    # REAPER folds punctuation in module filenames. Ambiguous keys cannot
    # identify a binary, even if one of the display names looks right.
    paths = {}
    for module in modules:
        key = re.sub(r'[^a-zA-Z0-9.]', '_', module.name).casefold()
        paths[key] = module if key not in paths else None
    active = False
    for line in data.decode('utf-8-sig', errors='replace').splitlines():
        if line.startswith('['):
            active = line.strip().lower() == '[vstcache]'
            continue
        if not active:
            continue
        match = re.fullmatch(r'([^=]+\.vst3)(?:<([0-9]+))?=[\da-f]+,([0-9]+)\{([a-f\d]{32})\}?,(.+)', line, re.I)
        if not match:
            continue
        filename, component, number, identity, label = match.groups()
        if component and component != number:
            continue
        module = paths.get(filename.casefold())
        title, _, flags = label.partition('!!!')
        name, _, suffix = title.partition(' (')
        if not module or not name.strip() or '\ufffd' in title or not title.isprintable():
            continue
        instrument = flags == 'VSTi'
        yield module, identity.upper(), name, suffix.partition(')')[0], instrument, title


def inventory(*, include_effects=False):
    home=Path.home()
    mac=sys.platform=='darwin'
    profile=home/'Library/Preferences' if mac else Path(os.environ.get('APPDATA',home))/'Steinberg'
    records={}
    def add(f,identity,name,vendor,version,category,origin):
        path=next((p for p in f.parents if p.suffix.lower()=='.vst3'),f)
        if path.suffix.lower()!='.vst3' or not path.is_absolute() or path.as_posix().startswith('//') or not path.exists():return
        path=path.resolve()
        ident=cid(identity)
        records[(ident,path)]=dict(cid=ident,plugin=name,vendor=vendor,plugin_version=version,format='VST3',
                                   plugin_path=str(path),category=category,discovered_via=origin)
    files=list(profile.glob('*/*VST3 Cache/vst3plugins.xml'))
    for cache in sorted(files,key=lambda f:f.stat().st_mtime_ns):
        try:
            for node in ET.parse(cache).iter('plugin'):
                f=Path(node.findtext('path',''))
                for c in node.findall('class'):
                    if c.findtext('category')!='Audio Module Class':continue
                    try:add(f,c.findtext('cid'),c.findtext('name'),c.findtext('vendor') or node.findtext('vendor'),
                            c.findtext('version'),c.findtext('subCategories'),'steinberg_cache')
                    except (ValueError,OSError):continue
        except (ET.ParseError,OSError):continue
    roots=[Path('/Library/Audio/Plug-Ins/VST3'),home/'Library/Audio/Plug-Ins/VST3'] if mac else [
        Path(os.environ.get('CommonProgramFiles','C:/Program Files/Common Files'))/'VST3',
        Path(os.environ.get('LOCALAPPDATA',home))/'Programs/Common/VST3']
    modules=set()
    for root in roots:
        if not root.is_dir():continue
        for folder,dirs,files in os.walk(root):
            modules.update(Path(folder)/name for name in files if name.lower().endswith('.vst3'))
            for name in list(dirs):
                if not name.lower().endswith('.vst3'):continue
                dirs.remove(name)
                f=Path(folder)/name
                modules.add(f)
                try:
                    m=_module_info(f/'Contents/Resources/moduleinfo.json')
                    for c in m.get('Classes',[]):
                        if c['Category']=='Audio Module Class':
                            add(f,c['CID'],c['Name'],c.get('Vendor') or m.get('Factory Info',{}).get('Vendor'),
                                c.get('Version',m.get('Version')),'|'.join(c.get('Sub Categories',[])),'moduleinfo')
                except (OSError,KeyError,ValueError,TypeError,AttributeError,RecursionError):continue
    known_paths={path for _,path in records}
    known_ids={identity for identity,_ in records}
    for path,identity,name,vendor,instrument,title in _reaper_classes(modules):
        try:
            if path.is_symlink():continue
            path=local(path)
            if (identity,path) not in records:
                if path in known_paths or identity in known_ids:continue
                add(path,identity,name,vendor,'','Instrument' if instrument else 'Fx','reaper_cache')
            row=records.get((identity,path))
            if row is not None:
                row['reaper_name']=('VST3i: ' if instrument else 'VST3: ')+title
        except (OSError,ValueError,RuntimeError):continue
    rows=(row for row in records.values() if include_effects or is_instrument(row))
    return sorted(rows,key=lambda x:(norm(x['plugin']),x['cid'],x['plugin_path']))

def select(rows,identity,plugin_path=None):
    found=[x for x in rows if x['cid']==cid(identity) and
           (not plugin_path or local(plugin_path)==Path(x['plugin_path']))]
    need(len(found)==1,'Expected one installed VST3 instrument matching CID. Check instrument_discover, scan plug-ins in the DAW or choose an unambiguous plugin_path.')
    return found[0]

def roots():
    h=Path.home()
    if sys.platform=='darwin':
        for base,scope in [(Path('/Library'),'system'),(h/'Library','user')]:
            yield base/'Audio/Presets',scope
            yield base/'Application Support/Native Instruments/FM8/Sounds',scope
    else:
        yield Path(os.environ.get('PROGRAMDATA','C:/ProgramData'))/'VST3 Presets','system'
        yield Path(os.environ.get('PUBLIC','C:/Users/Public'))/'Documents/VST3 Presets','system'
        for key,d in [('CommonProgramFiles(x86)','C:/Program Files (x86)/Common Files'),('CommonProgramFiles','C:/Program Files/Common Files')]:
            yield Path(os.environ.get(key,d))/'Native Instruments/FM8/Sounds','factory'
    yield h/'Documents/VST3 Presets','user'
    yield h/'Documents/Native Instruments/FM8','user'

def locator(obj):
    return 'qp1.'+base64.urlsafe_b64encode(json.dumps(obj,separators=(',',':'),ensure_ascii=False).encode()).decode().rstrip('=')

def decode(token):
    need(isinstance(token,str) and token.startswith('qp1.') and len(token)<=8192,'Copy preset_id from instrument_presets')
    obj=json.loads(base64.b64decode(token[4:]+'='*(-len(token)%4),altchars=b'-_',validate=True))
    need(type(obj)==list and locator(obj)==token and len(obj)>=2,'Invalid preset_id')
    return obj

def hashdata(b):
    return hashlib.sha256(b).hexdigest()

def program_key(info,p):
    return locator(['program',info['cid'],info['plugin_version'],p['list_id'],p['index'],p['name'],p['selector'],p['count']])

def file_info(p,ids,scope,root):
    kind=p.suffix.lower()
    adapter=FILE_ADAPTERS.get(kind)
    if adapter:
        if adapter.CID not in ids:return
        need(p.stat().st_size<=adapter.LIMIT,'Voice file too large')
        raw=p.read_bytes()
        button=adapter.identify(adapter.voice(raw))[0]
        ident=adapter.CID
        meta={}
    else:
        with p.open('rb') as f:header=f.read(40)
        if header[:4]!=b'VST3':return
        ident=cid(header[8:40].decode('ascii'))
        if ident not in ids:return
        need(p.stat().st_size<=MAX_STATE,'VST preset too large')
        raw=p.read_bytes()
        identity,chunks=parse_preset(raw)
        need(identity==ident,'Preset changed during read')
        meta={}
        if b'Info' in chunks and len(chunks[b'Info'])<1024*1024:
            try:
                meta={a.get('id'):a.get('value') for a in ET.fromstring(chunks[b'Info']).iter('Attribute')}
            except ET.ParseError:pass
        button=meta.get('PresetName') or meta.get('MediaName')
        if ident in VOICE_ADAPTERS:
            codec=VOICE_ADAPTERS[ident]
            button=codec.identify(codec.voice(chunks[b'Comp'],True))[0]
    info=ids[ident]
    dirs=p.relative_to(root).parts[:-1]
    lib=meta.get('MediaLibrary') or meta.get('LibraryName') or (dirs[0] if adapter and dirs else p.parent.name)
    category=meta.get('MusicalCategory') or meta.get('Category') or (dirs[-1] if len(dirs)>1 and adapter else None)
    h=hashdata(raw)
    row=dict(preset_id=locator([kind,ident,str(p),h]),format=kind,source=str(p),sha256=h,cid=ident,
             plugin=info['plugin'],vendor=info['vendor'],origin=scope,file_name=p.name,internal_name=button,
             library=lib,category=category,folder='/'.join(dirs),identity_verified=False)
    if 'category' in info:
        row['role']='instrument' if is_instrument(info) else 'effect'
    if 'reaper_name' in info:
        row['reaper_name']=info['reaper_name']
    return row

def matches(x,q):
    if q.get('cid') and x['cid']!=cid(q['cid']):return False
    fields=('plugin','vendor','library','category')
    if any(q.get(k) and norm(q[k]) not in norm(x.get(k)) for k in fields):return False
    if q.get('origin') and x.get('origin')!=q['origin']:return False
    term=norm(q.get('query'))
    if not term:return True
    texts=[norm(x.get(k)) for k in ('file_name','internal_name','plugin','vendor','library','category','folder')]
    if x.get('file_name'):texts.append(norm(Path(x['file_name']).stem))
    return term in texts if q.get('exact') else any(term in t for t in texts)

def search(rows,q):
    ids={x['cid']:x for x in rows if matches(x,{k:q[k] for k in ['cid','plugin','vendor'] if k in q})}
    if not ids:return [],0
    found=[]
    errors=0
    visited=set()
    folders=[(local(q['directory']),'custom')] if q.get('directory') else list(roots())
    for folder,scope in folders:
        if not folder.is_dir() or (q.get('origin') and q['origin']!=scope):continue
        for directory,dirs,files in os.walk(folder):
            dirs.sort()
            for f in sorted(files):
                if not f.lower().endswith(('.vstpreset',*FILE_ADAPTERS)):continue
                p=Path(directory)/f
                if p in visited or p.is_symlink():continue
                visited.add(p)
                try:
                    item=file_info(p,ids,scope,folder)
                    if item and matches(item,q):found.append(item)
                except (ValueError,UnicodeError,OSError,KeyError,IndexError,OverflowError):errors+=1
    return found,errors
