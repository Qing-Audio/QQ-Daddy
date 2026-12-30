"""Read one REAPER plug-in's user presets or an exported library on demand."""
import base64
import configparser
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import re

from mcp_mixdown import local, need, stamp
from reaper_presets import preset_bytes
from reaper_project import name_of, sha
from reaper_render import profile_for
from reaper_jsfx import identifier, preset_filename, script_id


def _label(text):
    need(0 < len(text) <= 1024 and text.isprintable() and text == text.strip(),
         'Invalid REAPER preset name')
    return text


def _rpl(raw, plugin, selected):
    lines = (line.strip() for line in BytesIO(raw) if line.strip())
    header = next(lines, b'').removeprefix(b'\xef\xbb\xbf').split(None, 1)
    need(len(header) == 2 and header[0] == b'<REAPER_PRESET_LIBRARY' and name_of(header[1]) == plugin,
         'Choose an RPL library for the exact plug-in')
    for index, line in enumerate(lines):
        if line == b'>':
            need(next(lines, None) is None, 'Unexpected data after RPL library')
            return
        title = line.split(None, 1)
        need(len(title) == 2 and title[0] == b'<PRESET', 'Expected a named RPL preset')
        data = bytearray()
        count = 0
        for part in lines:
            if part == b'>':
                break
            need(re.fullmatch(rb'[A-Za-z0-9+/]+={0,2}', part) and len(part) % 4 == 0,
                 'Invalid RPL data line')
            if index == selected:
                data.extend(base64.b64decode(part, validate=True))
            count += 1
        else:
            raise ValueError('Truncated RPL preset')
        need(count, 'Empty RPL preset')
        yield _label(name_of(title[1])), bytes(data)
    raise ValueError('Truncated RPL library')


def _profile(raw, selected):
    # User saves and imports share this file. Ignore unrelated settings.
    ini = configparser.ConfigParser(interpolation=None, delimiters=('=',))
    try:
        ini.read_string(raw.decode('utf-8-sig'))
        total = ini.getint('General', 'NbPresets')
        need(0 <= total <= 100000, 'Invalid REAPER preset count')
        for index in range(total):
            entry = ini[f'Preset{index}']
            data = bytearray()
            if index == selected:
                key, n = 'Data', 0
                while key in entry:
                    part = bytes.fromhex(entry[key])
                    need(len(part) > 1 and sum(part[:-1]) % 256 == part[-1], 'Damaged REAPER preset data')
                    data.extend(part[:-1])
                    n += 1
                    key = f'Data_{n}'
                need(data and len(data) == entry.getint('Len'), 'Incomplete REAPER preset')
            yield _label(entry['Name']), bytes(data)
    except (configparser.Error, KeyError) as exc:
        raise ValueError('Invalid REAPER user preset file') from exc


def _filename(plugin, module):
    if plugin.startswith('JS: '):
        key = identifier(module)
        need(plugin == 'JS: '+key, 'JSFX preset belongs to another script')
        return preset_filename(key)
    need(isinstance(module, str) and module, 'Expected a single plug-in filename')
    # EnumInstalledFX appends a component number to a VST3 shell path.
    # REAPER uses the basename before the first dot and that number in its INI.
    shell = re.fullmatch(r'([^<>]+\.vst3)<([0-9]{1,10})', module, re.I)
    if shell:
        module = shell[1]
    need(module.isprintable() and
         not any(c in module for c in '/\\:<>|?*"') and Path(module).stem not in ('.', '..'),
         'Expected a single plug-in filename')
    prefix = 'vst3' if plugin.startswith(('VST3: ', 'VST3i: ')) else 'vst'
    if shell:
        stem = module.partition('.')[0]
        need(prefix == 'vst3' and stem, 'Invalid VST3 shell component')
        return f'vst3-{stem}-{shell[2]}.ini'
    return f'{prefix}-{Path(module).stem}.ini'


def _file(exe, filename, path):
    if path is not None:
        need(isinstance(path, str), 'Choose an absolute RPL path')
        return local(path, ('.rpl',))
    need(exe, 'Locate REAPER before using a profile preset')
    folder = profile_for(exe)/'presets'
    need(not folder.is_symlink(), 'Expected a local REAPER preset directory')
    return folder/filename


def _read(file, plugin, selected=None):
    version = stamp(file)
    need(version[2] <= 64*1024**2, 'REAPER preset library exceeds 64 MiB')
    raw = preset_bytes(file, version)
    rows = _profile(raw, selected) if file.suffix.lower() == '.ini' else _rpl(raw, plugin, selected)
    return sha(raw), rows


def query(exe, plugin, module, path=None):
    from instrument_catalog import locator
    if plugin.startswith('JS: '):
        key = identifier(module)
        plugin = 'JS: '+key
        module = profile_for(exe)/'Effects'/key
    else:
        module = Path(module)
        key = module.name
    filename = _filename(plugin, key)
    file = _file(exe, filename, path)
    origin = 'rpl' if path is not None else 'profile'
    if path is None and not file.exists():
        if '<' in key:
            return dict(plugin=plugin, origin='none', presets=[])
        origin = 'factory'
        file = _file(exe, filename, str(module)+'.rpl')
        if not file.exists():
            return dict(plugin=plugin, origin='none', presets=[])
    signature, rows = _read(file, plugin)
    source = None if origin == 'profile' else str(file)
    presets = []
    for index, (label, _) in enumerate(rows):
        need(index < 100000, 'Too many REAPER presets')
        token = locator(['reaper', plugin, key, source, signature, index])
        need(len(token) <= 8192, 'Choose a shorter RPL path')
        presets.append(dict(name=label, index=index, preset_id=token))
    return dict(plugin=plugin, origin=origin, file_name=file.name, presets=presets)


@dataclass(frozen=True)
class LibraryPreset:
    filename: str
    name: str
    data: bytes

    def check_slot(self, state):
        if self.filename.startswith('js-'):
            key = script_id(state.splitlines()[0].decode('utf8'))
            need(self.filename == _filename('JS: '+key, key), 'JSFX preset file mismatch')
            return
        # The first four bytes are REAPER's VST identifier. The plug-in's
        # private payload stays opaque and only REAPER applies it.
        lines = state.splitlines()
        need(len(lines) >= 3 and len(self.data) >= 4 and
             base64.b64decode(lines[1].strip(), validate=True)[:4] == self.data[:4],
             'REAPER preset and VST slot identifiers differ')

    def name_edit(self, doc, rid):
        # PRESETNAME belongs to the slot, outside the plug-in block.
        from portable_projects import TEXT, encoded
        chain, start, end, block = doc.fx[rid]
        old = [i for i in chain.fields.get(b'PRESETNAME', []) if start < i < end]
        need(len(old) <= 1, 'Ambiguous slot preset name')
        pos = old[0] if old else block.end+1
        return pos, pos+len(old), b'      PRESETNAME '+encoded(self.name, TEXT, True)+doc.nl

    def stage(self, profile):
        # Give only the chosen record to the disposable instance, always at
        # index zero. Each REAPER Data field ends in its own byte sum.
        folder = profile/'presets'
        folder.mkdir()
        with (folder/self.filename).open('x', encoding='utf8', newline='\n') as f:
            f.write('[General]\nNbPresets=1\n\n[Preset0]\n')
            for n, pos in enumerate(range(0, len(self.data), 16384)):
                chunk = self.data[pos:pos+16384]
                key = f'Data_{n}' if n else 'Data'
                f.write(f'{key}={chunk.hex().upper()}{sum(chunk)%256:02X}\n')
            f.write(f'Len={len(self.data)}\nName={self.name}\n')


def resolve(token, plugin):
    from reaper_fx import executable
    need(len(token) == 6 and token[1] == plugin and isinstance(plugin, str),
         'REAPER preset belongs to a different plug-in')
    _, _, module, path, expected, index = token
    need(type(index) is int and 0 <= index < 100000, 'Invalid REAPER preset index')
    filename = _filename(plugin, module)
    file = _file(executable(), filename, path)
    signature, rows = _read(file, plugin, index)
    need(signature == expected, 'Preset library changed. Query presets again.')
    chosen = None
    for i, (name, data) in enumerate(rows):
        if i == index:
            chosen = LibraryPreset(filename, name, data)
    need(chosen, 'REAPER preset no longer exists')
    return file, chosen
