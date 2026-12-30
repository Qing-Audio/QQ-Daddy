"""Render a trusted saved local RPP with REAPER in a separate process.

This adapter has no live connection. All render directives and the profile belong
to the temporary job. Only a decoded, validated stereo WAV is published.
"""
import hashlib
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import ExitStack

from mcp_mixdown import digest, local, need, stamp
from portable_projects import limited
from reaper_render_extensions import ExtensionBlock, REFERENCE_SCRIPT, prepare_extensions, wait_for_render

RATES = (44100, 48000, 88200, 96000, 176400, 192000)
FX = {'VST', 'AU', 'JS', 'CLAP', 'DX', 'VIDEO_EFFECT'}
SHELLS = ('reaper-vstshells64.ini', 'reaper-vstshells.ini')
CACHE = ('reaper-vstplugins64.ini', 'reaper-vstplugins.ini', *SHELLS, 'reaper-auplugins64.ini',
         'reaper-auplugins.ini', 'reaper-clap-win64.ini', 'reaper-clap-macos.ini')
DELAY_RENDER = 16 << 16  # RENDER_SETTINGS bit for REAPER's native sample-load delay


def render_delay(q, timeout, instrument):
    # Keep at least five seconds of the existing timeout for startup and rendering.
    default = min(5, timeout - 5) if instrument else 0
    value = q.get('render_delay', default)
    need(type(value) is int and 0 <= value <= 60 and value < timeout,
         'Use a render_delay of 0 to 60 whole seconds, below timeout_seconds')
    return value


def executable():
    # Custom portable paths are a machine-side setting, never a tool argument.
    explicit = os.getenv('QQ_DADDY_REAPER')
    if explicit:
        choices = [Path(explicit)]
    elif sys.platform == 'win32':
        choices = [Path(os.environ.get('ProgramFiles',r'C:\Program Files'))/'REAPER (x64)'/'reaper.exe',
                   Path.home()/'AppData/Local/Programs/REAPER (x64)/reaper.exe']
        for letter in 'DE':
            choices.append(Path(letter+':/Program Files/REAPER (x64)/reaper.exe'))
    elif sys.platform == 'darwin':
        choices = [Path('/Applications/REAPER.app'), Path.home()/'Applications/REAPER.app']
    else:
        choices = []
    for p in choices:
        if sys.platform == 'darwin' and p.suffix.lower()=='.app':
            p = p/'Contents/MacOS/REAPER'
        if (p.is_absolute() and not str(p).replace('\\','/').startswith('//') and
                p.name.lower()==('reaper.exe' if sys.platform=='win32' else 'reaper') and
                p.is_file() and os.access(p,os.X_OK)):
            return p.resolve()
    return None


def profile_for(exe):
    if (exe.parent/'reaper.ini').is_file():
        return exe.parent
    if sys.platform == 'darwin':
        return Path.home()/'Library/Application Support/REAPER'
    return Path(os.getenv('APPDATA', str(Path.home()/'AppData/Roaming')))/'REAPER'


def prepare_profile(folder, exe, plugins, rate):
    # Disable scanning new plug-ins in this throwaway profile. Do not import
    # startup actions, user preferences, device assignments or a render queue.
    folder.mkdir()
    settings = ['[audioconfig]', 'mode=4', f'dummy_srate={rate}', '[REAPER]',
                'vst_scan=2', 'showlastproj=0', 'newprojdo=0', 'renderclosewhendone=4']
    if plugins:
        profile = profile_for(exe)
        src = profile/'reaper.ini'
        if src.is_file() and not src.is_symlink() and src.stat().st_size <= 4*1024**2:
            for line in src.read_text('utf-8',errors='replace').splitlines():
                if line.partition('=')[0].lower() in ('vstpath','vstpath64','clappath','clappath64'):
                    settings.append(line)
        for name in CACHE:
            f = profile/name
            if f.is_file() and not f.is_symlink() and f.stat().st_size <= 64*1024**2:
                shutil.copyfile(f,folder/name)
    config = folder/'reaper.ini'
    config.write_text('\n'.join(settings)+'\n',encoding='utf-8')
    return config


def quoted(s):
    for quote in ('"', "'", chr(96)):
        if quote not in s and not any(ord(c)<32 for c in s):
            return quote+s+quote
    raise ValueError('Unsupported path characters in REAPER file')


def file_ref(arg, parent):
    need(arg and not any(ord(c)<32 for c in arg),'Invalid RPP media name')
    if arg[0] in ('"', "'", chr(96)):
        end = arg.find(arg[0],1)
        need(end>1, 'Missing closing quote in media path')
        raw, tail = arg[1:end], arg[end+1:]
    else:
        raw = arg.split()[0]
        tail = arg[len(raw):]
    need(not tail or tail[0].isspace(),'Ambiguous media reference')
    need(not raw.replace('\\','/').startswith('//') and '://' not in raw,'Only local REAPER media are supported')
    path = Path(raw)
    need(':' not in raw[len(path.drive):] and (not path.drive or path.is_absolute()) and
         (not path.root or path.is_absolute()),
         'Use a project with locally resolved media')
    if not path.is_absolute():
        path = parent/path
    need(path.suffix.lower() not in ('.rpp','.rpp-bak','.rpp-prox','.rpp-prox-bak'),
         'Render subprojects in REAPER before submitting a standalone project')
    need(not path.is_symlink() and not path.is_reserved(),'Use regular local media files')
    path = path.resolve()
    need(not str(path).replace('\\','/').startswith('//'),'Only local REAPER media are supported')
    return path, tail


def inspect_rpp(raw, parent, *, extensions=None, allow_itemless=False):
    # Preserve track, envelope, routing and FX chunks. Never inherit a saved
    # destination, wildcard, secondary output format, stem or normalise option.
    lines, stack, files, plugins, missing = [], [], {}, set(), set()
    skip = tracks = items = rate = 0
    end = 0.
    item = None
    closed = False
    instrument = False
    scripts = set()
    data = raw.decode('utf-8-sig')
    need('\x00' not in data and '\r' not in data.replace('\r\n',''),'Invalid RPP text')
    extension = extensions if extensions is not None else ExtensionBlock()
    source = iter(data.split('\n'))
    for line in source:
        line = line.rstrip('\r')
        tok = line.strip().split(None,1)
        if not tok:
            continue
        key, arg = tok[0], tok[1] if len(tok)>1 else ''
        level = len(stack)
        need(not closed and level<512, 'Invalid RPP nesting or trailing data')
        if key.startswith('<'):
            name = key[1:]
            need(name and (level or name=='REAPER_PROJECT'), 'Expected a single REAPER project')
            tag = name.upper()
            if tag == 'EXTENSIONS':
                need(level==1 and extension.index is None and line.strip(' \t')=='<EXTENSIONS',
                     'Expected a single top-level EXTENSIONS block without arguments in RPP')
                extension.read(source, line, len(lines))
                if not extension.names:
                    lines.extend(extension.lines)
                continue
            need(tag not in ('OSARA_PEAKWATCHER','SWSSNAPSHOT'), f'{tag} must be inside EXTENSIONS in RPP')
            # RENDER_QUEUE must be rejected before the generic RENDER* filter.
            if tag in ('RENDER_QUEUE','REAPER_PROJECT_QUEUE','REAPER_PROJECT_BAY'):
                raise ValueError(f'Unsupported {tag} block in RPP. Use a standalone project without a queue or project bay.')
            need(not (tag=='SOURCE' and arg.upper().startswith(('RPP','PROJECT'))),
                 'Unsupported subproject SOURCE in RPP. Render subprojects in REAPER first.')
            if level==1 and tag.startswith('RENDER'):
                skip = level+1
            stack.append(name)
            if skip:
                continue
            if name=='TRACK' and level==1:
                tracks += 1
            if name=='ITEM' and level==2 and stack[-2]=='TRACK':
                item = {}
            if name in FX:
                plugins.add(name)
                if name == 'JS':
                    from reaper_jsfx import script_id
                    scripts.add(script_id(line))
                if arg.lstrip('"\'`').startswith(('VSTi: ', 'VST3i: ', 'AUi: ', 'CLAPi: ', 'DXi: ')):
                    instrument = True
        elif key=='>':
            need(level and not arg,'Malformed RPP block close')
            name = stack.pop()
            if skip:
                if skip==level:
                    skip = 0
                continue
            if name=='ITEM' and level==3 and item is not None:
                need(set(item)=={'POSITION','LENGTH'} and item['LENGTH']>=0,'Incomplete item bounds')
                end = max(end,item['POSITION']+item['LENGTH'])
                items += 1
                item = None
            closed = not stack
        elif not level:
            raise ValueError('Expected a REAPER project header')
        elif skip:
            continue
        elif key.upper() in ('EXTENSIONS','OSARA_PEAKWATCHER','SWSSNAPSHOT','RENDER_QUEUE','REAPER_PROJECT_QUEUE','REAPER_PROJECT_BAY'):
            raise ValueError(f'Unsupported or malformed {key.upper()} entry in RPP')
        elif level==1 and key.upper().startswith('RENDER'):
            continue
        elif level==1 and key=='SAMPLERATE':
            rate = int(arg.split()[0]) if arg else 0
            continue
        elif key=='FILE' and stack[-1]=='SOURCE':
            path, tail = file_ref(arg,parent)
            if not path.is_file():
                missing.add(path)
            elif path not in files:
                files[path] = stamp(path)
            line = '  '*level+'FILE '+quoted(str(path))+tail
        elif level==3 and stack[-1]=='ITEM' and item is not None and key in ('POSITION','LENGTH'):
            need(arg and key not in item,'Missing or ambiguous item boundaries')
            value = float(arg.split()[0])
            need(math.isfinite(value),'Invalid RPP position')
            item[key] = value
        lines.append(line)
    need(closed and not stack and tracks and (items or allow_itemless) and math.isfinite(end),
         'Missing tracks/items or incomplete RPP')
    meta = dict(tracks=tracks,items=items,project_rate=rate,item_end=end,has_instrument=instrument)
    if scripts:
        meta['jsfx'] = sorted(scripts)
    meta.update(extension.describe())
    return lines,files,plugins,missing,meta


def make_copy(lines, folder, a, b, rate, *, render_delay=0):
    need('$' not in str(folder), 'Choose an output directory without REAPER wildcard characters')
    header = ['  RENDER_FILE '+quoted(str(folder)), '  RENDER_PATTERN "mix"',
              f'  RENDER_FMT 0 2 {rate}', '  RENDER_1X 0 0', f'  RENDER_RANGE 0 {a:.12f} {b:.12f} 0 0',
              '  RENDER_RESAMPLE 3 0 1', '  RENDER_ADDTOPROJ 0',
              f'  RENDER_STEMS {DELAY_RENDER if render_delay else 0}',
              '  RENDER_DITHER 0', f'  SAMPLERATE {rate} 1 0', '  <RENDER_CFG', '    ZXZhdxgAAA==','  >']
    if render_delay:
        header.append(f'  RENDER_QDELAY {render_delay}')
    path = folder/'job.rpp'
    with path.open('x',encoding='utf-8',newline='\n') as f:
        for line in (lines[:1], header, lines[1:]):
            f.writelines(x+'\n' for x in line)
    return path


def uses_shell(profile, lines):
    """Match both REAPER's component number and VST3 class in the shell cache."""
    ids = {m[1].lower() for line in lines if line.lstrip().startswith('<VST ')
           if (m := re.search(r'\s([0-9]+\{[a-fA-F0-9]{32})\}', line))}
    if ids:
        for name in SHELLS:
            cache = profile/name
            if cache.is_file() and not cache.is_symlink() and cache.stat().st_size <= 64*1024**2:
                with cache.open(encoding='utf8', errors='replace') as f:
                    if any(line.partition('=')[2].strip().lower() in ids for line in f if line.startswith('pl')):
                        return True
    return False


def launch(exe, job, ini, timeout, *, reference=False, shell=False):
    cmd = [str(exe),'-newinst','-noactivate','-nosplash','-cfgfile',str(ini)]
    if reference or shell:
        script = job.parent/'render.lua'
        script.write_text('local shell='+str(shell).lower()+'\n'+REFERENCE_SCRIPT, encoding='utf8')
        cmd.extend([str(job),str(script)])
    else:
        cmd.extend(['-renderproject',str(job)])
    kw = {}
    if sys.platform == 'win32':
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 0
        kw.update(startupinfo=si,creationflags=subprocess.CREATE_NO_WINDOW)
    env = dict(os.environ)
    # A frozen CLI must not redirect the host to its own bundled libraries.
    for key in ('PYTHONPATH','PYTHONHOME','DYLD_LIBRARY_PATH','DYLD_INSERT_LIBRARIES'):
        env.pop(key,None)
    env.update(TMPDIR=str(ini.parent), TEMP=str(ini.parent), TMP=str(ini.parent))
    if reference and sys.platform == 'win32':
        env.update(APPDATA=str(ini.parent), LOCALAPPDATA=str(ini.parent))
    proc = subprocess.Popen(cmd,cwd=job.parent,env=env,stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**kw)
    try:
        code = wait_for_render(proc, job.parent, timeout) if reference or shell else proc.wait(timeout=timeout)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        proc.kill()
        proc.wait()
        if not isinstance(exc,subprocess.TimeoutExpired):
            raise
        raise ValueError('REAPER render timed out. Check first launch, missing media and plug-in dialogs in REAPER.') from exc
    need(code==0,f'REAPER exited with code {code}. No WAV delivered.')


def publish(wav,dest):
    # Hard-link within the destination volume atomically, with no replacement.
    try:
        os.link(wav,dest)
    except FileExistsError:
        raise
    except OSError:
        # Removable volumes such as exFAT may not support links.
        owned = None
        try:
            with wav.open('rb') as source, dest.open('xb') as target:
                owned = os.fstat(target.fileno())
                shutil.copyfileobj(source,target,length=1024*1024)
        except OSError:
            if owned is not None and dest.exists() and os.path.samestat(dest.lstat(),owned):
                dest.unlink()
            raise


def _extension_render(work, original, extension, result, compare, render_pass, checked):
    """Prefer the mix rendered with extension state. Never publish a diagnostic pass."""
    from mixdown_audio import verify
    report = dict(status='unavailable' if compare else 'not_requested', records_confirmed=False)
    result['extension_comparison'] = report
    errors = (OSError, ValueError, RuntimeError, subprocess.SubprocessError)
    candidate = None
    try:
        wav, plan = render_pass(original, reference=True)
        check = checked(plan)
        candidate = wav, check
        loaded = original/'loaded.rpp'
        need(loaded.is_file() and not loaded.is_symlink(), 'Extension readback missing.')
        readback = ExtensionBlock()
        with loaded.open('rb') as f:
            inspect_rpp(limited(f), original, extensions=readback, allow_itemless=result.get('items') == 0)
        need(not (extension.records - readback.records), 'Extension records changed or missing after load.')
    except errors as exc:
        result['warnings'].append(f'Could not confirm the extension render ({exc}). Trying the isolated mix.')
    else:
        report.update(selected='with_extensions', records_confirmed=True)
        if not compare:
            return candidate
        try:
            other, _ = render_pass(work)
            compared = verify(plan, reference=str(other))
            need(compared['sha256']==check['sha256'], 'Primary mix changed during comparison')
            identical = compared['comparison']['identical']
            report['status'] = 'identical' if identical else 'different'
            if not identical:
                result['warnings'].append('The two renders differ. Kept the mix with extensions. Other plug-ins may vary between runs.')
            return wav, compared
        except errors as exc:
            result['warnings'].append(f'Comparison unavailable ({exc}). Kept the verified mix with extensions.')
            return candidate

    try:
        wav, plan = render_pass(work)
        check = checked(plan)
    except errors:
        if not candidate:
            raise
        report['selected'] = 'unconfirmed'
        result['warnings'].append('Only the original pass yielded valid audio. Extension state could not be confirmed.')
        return candidate
    report['selected'] = 'isolated'
    result['omitted_extensions'] = sorted(extension.names)
    result['warnings'].append('Using the isolated mix without project extension records. Check the sound before use.')
    return wav, check


def execute(q, *, preview_bytes=None):
    allowed = {'op','action','source','destination','source_sha256','start','end','sample_rate',
               'trusted','timeout_seconds','compare_extensions','render_delay'}
    need(set(q)<=allowed and q.get('action','check') in ('check','render'),'Use check or render with documented fields')
    need(isinstance(q.get('source'),str),'Provide an absolute local .rpp path')
    src = local(q['source'],('.rpp',))
    original = stamp(src)
    with src.open('rb') as f:
        raw = limited(f)
    sha = hashlib.sha256(raw).hexdigest()
    need(stamp(src)==original,'RPP changed during preflight')
    render = q.get('action')=='render'
    if render or 'source_sha256' in q:
        need(q.get('source_sha256')==sha,'Project changed or hash missing. Repeat check.')
    if render:
        need(q.get('trusted') is True,'Only render trusted projects. REAPER loads local plug-ins and project state.')
    compare = q.get('compare_extensions', False)
    need(type(compare) is bool,'compare_extensions must be a boolean')
    extension = ExtensionBlock()
    # A preview can isolate tracks in memory. Keep validating the original fingerprint
    # and resolve relative media at the original project, never the preview folder.
    content = raw if preview_bytes is None else preview_bytes
    # Isolating a return or folder can remove every item. Only a bounded preview
    # has an explicit duration and can report silence without publishing a WAV.
    lines,files,plugins,missing,meta = inspect_rpp(content,src.parent,extensions=extension,
        allow_itemless=preview_bytes is not None and 'end' in q)
    if preview_bytes is not None:
        meta['media_identity'] = hashlib.sha256(repr(sorted(files.items())).encode()).hexdigest()
    native = bool(extension.names) and (compare or 'native' in extension.kinds)
    if native:
        meta.pop('omitted_extensions', None)
        meta.update(extension_block='native', extension_records=sorted(extension.names))
    rate = q.get('sample_rate',meta['project_rate'] or 48000)
    need(type(rate) is int and rate in RATES,'Choose 44100, 48000, 88200, 96000, 176400 or 192000 Hz')
    a,b = q.get('start',0),q.get('end',meta['item_end'])
    need(all(type(n) in (int,float) and math.isfinite(n) for n in (a,b)) and 0<=a<b<=86400,
         'Specify start and end in project seconds (0 through 86400)')
    frames = round((b-a)*rate)
    need(0<frames and frames*6<2**32-2**24,'Use a shorter range for a standard WAV')
    timeout = q.get('timeout_seconds',900)
    need(type(timeout) is int and 5<=timeout<=7200,'Use a timeout between 5 and 7200 seconds')
    delay = render_delay(q, timeout, meta['has_instrument'])
    exe = executable()
    issues = []
    if not exe:
        issues.append('Install REAPER or set QQ_DADDY_REAPER to the executable or REAPER.app, then repeat check.')
    elif not render and meta.get('jsfx'):
        from reaper_jsfx import prepare
        try:
            prepare(profile_for(exe), None, meta['jsfx'])
        except (ValueError, OSError) as exc:
            issues.append(f'Check JSFX sources in REAPER: {exc}')
    if missing:
        issues.append('Relink missing media in REAPER, save, and repeat check.')
    dest = None
    if 'destination' in q:
        need(isinstance(q['destination'],str),'Use an absolute new WAV filename')
        dest = local(q['destination'],('.wav',))
        if dest.exists() or dest.is_symlink():
            issues.append('Choose a new WAV path. Existing files are never overwritten.')
        if '$' in str(dest.parent):
            issues.append('Choose an output directory without REAPER wildcard characters.')
        if shutil.disk_usage(dest.parent).free < frames*6+len(raw)+16777216:
            issues.append('Not enough space for the selected range.')
    if not render and 'destination' not in q:
        issues.append('Provide a new local .wav destination to check output readiness.')
    result = dict(scope='saved_rpp_master',live_host=False,engine='REAPER',host_found=bool(exe),
                  source_sha256=sha,ready=not issues,blocking=issues,media_count=len(files),
                  missing_media=len(missing),missing_names=sorted(x.name for x in missing)[:20],
                  plugin_types=sorted(plugins),plugins_verified=False,start=a,end=b,sample_rate=rate,
                  channels=2,encoding='PCM_24',expected_frames=frames,render_delay=delay,**meta)
    result['warnings'] = ['Saved project only. Check the master mix, routing and tail by listening.']
    if native and not render:
        result['warnings'].append('A disposable REAPER instance will try installed local extensions. '
                                  'If they cannot load, the isolated mix may sound different.')
    if 'omitted_extensions' in meta:
        names = ', '.join(meta['omitted_extensions'])
        result['warnings'].append(f'Temporary render copy omits {names}. Source unchanged. Verify the current mix in REAPER.')
    if plugins:
        result['warnings'].append('FX, instruments, sample libraries and external hardware are not verified. Compare with a manual reference.')
    if 'end' not in q:
        result['warnings'].append('End defaults to the last item boundary. Specify end to include effect tails.')
    if not render:
        return dict(result,rendered=False)
    need(dest is not None,'Provide a new local .wav destination')
    need(not issues,' '.join(issues))
    from mixdown_audio import verify

    shell = 'VST' in plugins and uses_shell(profile_for(exe), lines)

    def render_pass(work, reference=False):
        if shell and not reference:
            work = Path(scratch.enter_context(tempfile.TemporaryDirectory(prefix='qd-shell-')))
        folder = work
        if meta.get('jsfx') and not shell:
            # Never put the user's script sources in a shared output folder.
            folder = Path(scratch.enter_context(tempfile.TemporaryDirectory(prefix='qd-jsfx-')))
        ini = prepare_profile(folder/'profile',exe,plugins,rate)
        if meta.get('jsfx'):
            from reaper_jsfx import prepare
            prepare(profile_for(exe), ini.parent, meta['jsfx'])
        rows = lines
        if reference:
            need(prepare_extensions(profile_for(exe),ini.parent), 'No local extension binaries available.')
            rows = extension.with_records(lines)
        job = make_copy(rows,work,a,b,rate,render_delay=delay)
        if shell:
            launch(exe,job,ini,timeout,reference=reference,shell=True)
        elif reference:
            launch(exe,job,ini,timeout,reference=True)
        else:
            launch(exe,job,ini,timeout)
        wav = work/'mix.wav'
        need(wav.is_file() and not wav.is_symlink() and list(work.glob('*.wav'))==[wav],
             'REAPER did not return a single WAV. Check source media and plug-in dialogs.')
        plan = dict(output=str(wav),sample_rate=rate,encoding='PCM_24',left_seconds=a,right_seconds=b)
        return wav, plan

    def checked(plan):
        check = verify(plan)
        need(preview_bytes is not None or not check['silent'],
             'REAPER returned silence. Check the range, mute, routing, libraries and FX. No output saved.')
        return check

    with tempfile.TemporaryDirectory(dir=dest.parent,prefix='qd-reaper-') as name, ExitStack() as scratch:
        work = Path(name)
        if native:
            # Keep local binary copies out of shared or synchronized output folders.
            private = Path(scratch.enter_context(tempfile.TemporaryDirectory(prefix='qd-reference-')))
            wav,check = _extension_render(work, private, extension, result, compare, render_pass, checked)
        else:
            wav,plan = render_pass(work)
            check = checked(plan)
        need(stamp(src)==original and digest(src)==sha and all(stamp(p)==st for p,st in files.items()),
             'Source or media changed while rendering. Repeat check.')
        check['requires_review']=['master routing','FX and instruments','listen to opening, transitions and tail']
        publish(wav,dest)
        check['output'] = str(dest)
        need(digest(dest)==check['sha256'],'Published WAV changed during verification')
        return dict(result,rendered=True,output=str(dest),verification=check)
