"""Local REAPER single-slot presets. Never deserialize a vendor's private state."""
import re

from mcp_mixdown import local, need, stamp
from plugin_state import MAX_STATE
from reaper_project import Document, publish, sha

FORMATS = ('.rfxchain', '.vstpreset')


def chain(state):
    return b'BYPASS 0 0 0\n' + state.rstrip(b'\r\n') + b'\nWAK 0 0\n'


def unpack(raw):
    """Accept one plain online slot, never arbitrary REAPER project directives."""
    from reaper_fx import slot_state
    wrapper = b'<REAPER_PROJECT 0.1\n  <TRACK\n    <FXCHAIN\n'
    doc = Document(wrapper + raw + b'\n    >\n  >\n>\n')
    state = slot_state(doc, 'track-1/fx0')
    # Preserve the plug-in chunk exactly. Chain-level GUIDs and other routing metadata
    # are deliberately not part of a portable single-slot preset.
    start = raw.splitlines()[0].strip() if raw else b''
    need(start == b'BYPASS 0 0 0' and raw.strip().splitlines() == chain(state).strip().splitlines(),
         'Use a single-slot RfxChain exported by reaper.fx save_preset')
    return doc.idx.rows['track-1/fx0'].values['name'], state


def vst3_id(state):
    match = re.search(rb'\{([0-9A-Fa-f]{32})\}', state.splitlines()[0])
    need(match, 'Cannot verify the VST3 class of this slot')
    return match[1].decode().upper()


def preset_bytes(file, version):
    """Bound the allocation by this file's measured size even on Windows."""
    size = version[2]
    need(size <= MAX_STATE, 'Preset exceeds 256 MiB')
    with file.open('rb') as stream:
        raw = stream.read(size + 1)
    need(len(raw) == size and stamp(file) == version, 'Preset changed while reading')
    return raw


def read(path, fingerprint):
    need(isinstance(path, str), 'Supply a local preset path and fingerprint')
    file = local(path, FORMATS)
    raw = preset_bytes(file, stamp(file))
    need(sha(raw) == fingerprint, 'Preset changed. Query the preset again.')
    return file, raw


def selection(q, name=None):
    """Resolve a REAPER library entry, standard VST3 ID, or a local file and hash."""
    if 'preset_id' not in q:
        return read(q.get('preset'), q.get('preset_sha256'))
    from instrument_catalog import decode
    need(not q.keys() & {'preset','preset_sha256'}, 'Pass either preset_id or the preset path and hash')
    token = decode(q['preset_id'])
    if token[0] == 'reaper':
        from reaper_preset_library import resolve
        return resolve(token, name)
    need(len(token) == 4 and token[0] == '.vstpreset', 'Choose a standard VST3 file result from instrument_presets')
    _, cid, path, fingerprint = token
    file, raw = read(path, fingerprint)
    need(file.suffix.lower() == '.vstpreset' and raw[:4] == b'VST3'
         and raw[8:40].decode('ascii').upper() == cid, 'Preset identity changed. Query the preset again.')
    return file, raw


def load(q, name, original):
    """Return verified slot bytes or a standard preset to be loaded by the host."""
    if original.split(None, 1)[0] == b'<JS':
        from reaper_jsfx import identifier, script_id
        key = script_id(original.splitlines()[0].decode('utf8'))
        need(key == identifier(name), 'JSFX script changed')
        file, raw = selection(q, 'JS: '+key)
    else:
        file, raw = selection(q, name)
    if file.suffix.lower() in ('.ini', '.rpl'):
        raw.check_slot(original)
        return original, raw
    if file.suffix.lower() == '.vstpreset':
        from plugin_state import parse_preset
        cid, _ = parse_preset(raw)
        need(name.startswith(('VST3i: ', 'VST3: ')) and cid == vst3_id(original),
             'VST3 preset class does not match the selected plug-in')
        return original, raw
    title, state = unpack(raw)
    need(title == name and state.splitlines()[0].strip() == original.splitlines()[0].strip(),
         'The preset belongs to another plug-in')
    return state, None


def save(q, source, signature, name, state):
    need(isinstance(q.get('destination'), str), 'Choose a new RfxChain file')
    path = local(q['destination'], ('.rfxchain',))
    need(not path.exists(), 'Choose a new RfxChain file')
    raw = chain(state)
    title, slot = unpack(raw)
    need(title == name and slot.splitlines() == state.splitlines(), 'Preset readback mismatch')
    return dict(source_sha256=signature, result=dict(name=name, format='RfxChain', verified=True,
                **publish(path, raw, source, signature)))
