"""Inspect RPP extension records by content and prepare an isolated native render."""
from collections import Counter
import hashlib
import re
import shutil
import subprocess
import sys
import time

from mcp_mixdown import need, stamp


_WATCHER = 'WATCHER NONE TYPE 0 FOLLOW 0 LEVEL 0 HOLD 0 NOTIFY 1 1'.split()
_GUID = r'\{[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}\}'
_NUMBER = r' -?[0-9]+(?:\.[0-9]+)?'
# Project structures must not be interpreted as extension metadata.
_PROJECT = {'REAPER_PROJECT', 'EXTENSIONS', 'RENDER_QUEUE', 'REAPER_PROJECT_QUEUE',
            'REAPER_PROJECT_BAY', 'SOURCE', 'FILE', 'FILE0', 'ITEM'}


def _simple_snapshot(args, body):
    if not re.fullmatch(r'"[^"]*" \d+ \d+ \d+ "[^"]*"', args) or not body:
        return False
    rows = iter(body)
    for track in rows:
        if not re.fullmatch(rf'<TRACK {_GUID}(?:{_NUMBER}){{15}}', track):
            return False
        if not re.fullmatch(r'NAME "[^"]*" \d+', next(rows, '')):
            return False
        for field in rows:
            if field == '>':
                break
            if not re.fullmatch(rf'HWOUT(?:{_NUMBER}){{7}} -?\d+:U -?\d+', field):
                return False
        else:
            return False
    return True


def _kind(args, body):
    # The extension identifier is deliberately not an input to classification.
    if not args and len(body) == 2 and all(s.isascii() and s.split() == _WATCHER for s in body):
        return 'unbound'
    if _simple_snapshot(args, body):
        return 'snapshot'
    if not args and not body:
        return 'empty'
    if not args or re.fullmatch(r'"[^"]*"', args):
        fields = body[1:-1] if body[:1] == ['<GROUP'] and body[-1:] == ['>'] else body
        if fields and all(re.fullmatch(r'COLOR [0-9]{1,8}|LABEL "[^"]*"', s) for s in fields):
            return 'display'
    return 'native'


class ExtensionBlock:
    """Track the original location and records for host readback. Never edit the source."""
    def __init__(self):
        self.lines = []
        self.index = None
        self.records = Counter()
        self.kinds = set()
        self.names = set()

    def read(self, source, header, index):
        self.index = index
        self.lines.append(header)
        depth = 0
        for raw in source:
            line = raw.removesuffix('\r')
            self.lines.append(line)
            text = line.strip(' \t')
            if not text:
                continue
            need(len(text) <= 65536 and not re.search(r'[\x00-\x08\x0a-\x1f\x7f]', text),
                 'Unsupported EXTENSIONS data in RPP')
            if text.startswith('>'):
                need(text == '>', 'Malformed EXTENSIONS close in RPP')
                if depth == 0:
                    return
                depth -= 1
                if depth == 0:
                    self.kinds.add(_kind(args, body))
                    self.names.add(name)
                    self.records[signature.digest()] += 1
                    continue
            else:
                tok = text.split(None, 1)
                key = tok[0].removeprefix('<')
                if key.upper() in _PROJECT:
                    raise ValueError(f'Unsupported {key} inside EXTENSIONS in RPP')
                if text.startswith('<'):
                    need(depth < 509, 'Invalid EXTENSIONS nesting')
                    depth += 1
                    if depth == 1:
                        need(key and key.upper() != 'TRACK',
                             'Malformed EXTENSIONS header in RPP')
                        name = key if re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.:&-]{0,95}', key) else 'unknown'
                        args = tok[1] if len(tok)>1 else ''
                        signature = hashlib.sha256((text+'\n').encode())
                        body = []
                        continue
                if not depth:
                    # A configuration extension may also serialize standalone rows.
                    # Never infer their effect from the first word.
                    self.kinds.add('native')
                    self.names.add(key if re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.:&-]{0,95}', key) else 'unknown')
                    self.records[hashlib.sha256((text+'\n').encode()).digest()] += 1
                    continue
            body.append(text)
            signature.update((text+'\n').encode())
        raise ValueError('Unclosed EXTENSIONS block in RPP')

    def with_records(self, lines):
        return lines[:self.index] + self.lines + lines[self.index:]

    def describe(self):
        if self.index is None:
            return {}
        if not self.names:
            return dict(extension_block='empty')
        if 'native' in self.kinds:
            return dict(extension_block='native', extension_records=sorted(self.names))
        # Preserve the original API label for the inactive pair format.
        kind = 'osara_peakwatcher_default' if self.kinds == {'unbound'} else 'omitted'
        return dict(extension_block=kind, omitted_extensions=sorted(self.names))


def prepare_extensions(profile, folder):
    """Use local installed REAPER extensions only. No source-specified plug-in paths."""
    source = profile/'UserPlugins'
    if (not source.is_dir() or source.is_symlink() or source.resolve() != source.absolute()
            or str(source).replace('\\','/').startswith('//')):
        return False
    target = folder/'UserPlugins'
    target.mkdir()
    suffix = {'win32':'.dll', 'darwin':'.dylib'}.get(sys.platform, '.so')
    found = False
    for path in source.glob('reaper_*'+suffix):
        if path.is_symlink() or not path.is_file():
            continue
        before = stamp(path)
        shutil.copyfile(path, target/path.name)
        need(stamp(path)==before, 'Installed extension changed during setup')
        found = True
    if not found:
        return False

    # Avoid the accessibility setup dialog in a fresh instance. Copy only the
    # factory map and numeric initialization flags, never user shortcuts or scripts.
    keymap = profile/'KeyMaps'/'OSARA.ReaperKeyMap'
    state = profile/'reaper-extstate.ini'
    if (keymap.is_file() and state.is_file() and not keymap.is_symlink() and not state.is_symlink()
            and stamp(keymap)[2] <= 4*1024**2 and stamp(state)[2] <= 4*1024**2):
        section = False
        flags = []
        for line in state.read_text('utf-8-sig',errors='replace').splitlines():
            if line.startswith('['):
                section = line.lower() == '[osara]'
            elif section and re.fullmatch(r'(?:reaperOptimalConfigVersion|lastUpdateCheck)=[0-9]+',line):
                flags.append(line)
        if flags:
            (folder/'KeyMaps').mkdir(exist_ok=True)
            shutil.copyfile(keymap,folder/'KeyMaps'/keymap.name)
            shutil.copyfile(keymap,folder/'reaper-kb.ini')
            (folder/'reaper-extstate.ini').write_text('[osara]\n'+'\n'.join(flags)+'\n',encoding='ascii')
    return True


def _load_warning(pid):
    """Only detect a load warning owned by our child. Never dismiss other windows."""
    if sys.platform != 'win32':
        return False
    import ctypes as c
    from ctypes import wintypes as w
    user = c.WinDLL('user32')
    user.FindWindowExW.restype = w.HWND
    previous = None
    owner = w.DWORD()
    for _ in range(32):
        hwnd = user.FindWindowExW(None,w.HWND(previous),None,'Project Load Warning')
        if not hwnd:
            break
        if user.GetWindowThreadProcessId(w.HWND(hwnd),c.byref(owner)) and owner.value == pid:
            return True
        previous = hwnd
    return False


def wait_for_render(proc, folder, timeout):
    deadline = time.monotonic() + timeout
    proof = folder/'loaded.rpp'
    while not proof.exists():
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise subprocess.TimeoutExpired(proc.args, timeout)
        try:
            return proc.wait(timeout=min(0.5, remaining))
        except subprocess.TimeoutExpired:
            if _load_warning(proc.pid):
                raise ValueError('REAPER reported a project load warning.')
    return proc.wait(timeout=max(0, deadline - time.monotonic()))


# Runs inside one disposable instance. Check the job, profile and render targets
# before saving a readback copy and rendering with the project's saved settings.
REFERENCE_SCRIPT = r"""
local r = reaper
local root = debug.getinfo(1,'S').source:sub(2):match('^(.*[/\\])')
local function norm(s)
  s=s:gsub('\\','/'):gsub('/$','')
  if package.config:sub(1,1)=='\\' then s=s:lower() end
  return s
end
-- A shell may finish initialization on the main event loop. Let REAPER
-- process its callbacks before starting the single offline render.
local deadline=r.time_precise()+(shell and 1.5 or 0)
local function render()
  if r.time_precise()<deadline then return r.defer(render) end
  local p,name=r.EnumProjects(-1)
  if r.EnumProjects(1) or r.GetPlayState()~=0 or norm(name)~=norm(root..'job.rpp')
     or norm(r.get_ini_file())~=norm(root..'profile/reaper.ini') then return end
  local _,out=r.GetSetProjectInfo_String(p,'RENDER_FILE','',false)
  local _,stem=r.GetSetProjectInfo_String(p,'RENDER_PATTERN','',false)
  local _,targets=r.GetSetProjectInfo_String(p,'RENDER_TARGETS','',false)
  if norm(out)==norm(root) and stem=='mix' and norm(targets)==norm(root..'mix.wav') then
    r.Main_SaveProjectEx(p, root..'loaded.rpp',0)
    r.Main_OnCommand(42230,0)
  end
  if r.IsProjectDirty(p)==0 and not r.EnumProjects(1) then r.Main_OnCommand(40004,0) end
end
render()
"""
