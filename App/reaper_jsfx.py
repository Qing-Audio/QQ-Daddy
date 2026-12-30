"""Identify JSFX by their Effects-relative path and stage trusted script sources."""
import os
from pathlib import Path
import posixpath
import re

from mcp_mixdown import need, stamp


def identifier(value):
    need(isinstance(value, str) and 0 < len(value) <= 1024 and value.isprintable(),
         'Expected a JSFX identifier')
    parts = value.replace('\\', '/').split('/')
    need(all(p and not p.endswith((' ', '.')) and not any(c in p for c in ':<>|?*"') and not Path(p).is_reserved()
             for p in parts), 'Use a relative JSFX path inside Effects')
    return '/'.join(parts)


def script_id(header):
    match = re.match(r"""^\s*<JS\s+(?:(["'`])(.+?)\1|([^"'\s`]\S*))(?:\s|$)""", header)
    need(match, 'Invalid JSFX slot header')
    return identifier(match[2] or match[3])


def preset_filename(key):
    return 'js-'+key.replace('\\', '_').replace('/', '_').replace('.', '_')+'.ini'


def _linked(path):
    return path.is_symlink() or bool(getattr(path.lstat(), 'st_file_attributes', 0) & 0x400)


def _source(root, key):
    path = root
    for part in key.split('/'):
        path = path/part
        need(path.exists() and not _linked(path), 'Missing or linked JSFX file: '+key)
    need(path.is_file(), 'Expected a JSFX file: '+key)
    return path


def _catalog_files(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not _linked(Path(base)/d)]
        for name in files:
            path = Path(base)/name
            # Catalog discovery does not need preset banks, samples or imports.
            if path.suffix.lower() in ('.rpl', '.jsfx-inc'):
                continue
            try:
                if _linked(path) or not path.is_file() or path.stat().st_size > 4*1024**2:
                    continue
                with path.open('rb') as stream:
                    head = stream.read(16384).removeprefix(b'\xef\xbb\xbf')
                if b'\0' not in head and re.search(rb'(?m)^[ \t]*desc:', head):
                    yield identifier(path.relative_to(root).as_posix())
            except (OSError, ValueError):
                continue


def prepare(profile, target, scripts=None):
    """Stage scripts in a fresh profile. A check with no target only validates sources."""
    root = profile/'Effects'
    if not root.is_dir() and scripts is None:
        return
    need(root.is_dir() and not _linked(root), 'Locate a local REAPER Effects directory')
    pending = list(_catalog_files(root) if scripts is None else scripts)
    seen = set()
    total = 0
    while pending:
        key = identifier(pending.pop())
        if key in seen:
            continue
        seen.add(key)
        path = _source(root, key)
        before = stamp(path)
        total += before[2]
        need(before[2] <= 4*1024**2 and total <= 64*1024**2, 'JSFX sources exceed the job size limit')
        with path.open('rb') as stream:
            data = stream.read(before[2]+1)
        need(len(data) == before[2] and stamp(path) == before and b'\0' not in data,
             'JSFX must be a stable text file')
        if target is not None:
            dest = target/'Effects'/key
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open('xb') as output:
                output.write(data)
        if scripts is None:
            continue
        for match in re.finditer(rb'(?m)^[ \t]*import[ \t]+([^\r\n]+)', data):
            dep = match[1].partition(b'//')[0].strip().decode('utf8').replace('\\', '/')
            need(dep and not dep.startswith('/') and ':' not in dep, 'Use a local JSFX import')
            # A shared library may live one level up, but still inside Effects.
            adjacent = identifier(posixpath.normpath(posixpath.join(posixpath.dirname(key), dep)))
            pending.append(adjacent if (root/adjacent).is_file() else identifier(dep))
