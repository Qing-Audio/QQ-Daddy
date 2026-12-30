"""Address saved REAPER objects and convert musical positions without a host."""
from mcp_mixdown import need
from reaper_project import Document, local_rpp, read_project, sha, val


def seconds(doc, positions):
    need(type(positions) is list and 1 <= len(positions) <= 4096, 'Provide 1..4096 bar positions')
    clock = doc.args(doc.root, 'TEMPO', [])
    need(len(clock) >= 3, 'No explicit tempo and meter. Use project seconds.')
    for env in doc.root.find(b'TEMPOENVEX'):
        need(not any(line.split()[:1] == [b'PT'] for line in doc.lines[env.start:env.end]),
             'Tempo map present. Use a region or project seconds.')
    bpm = val(float(clock[0]), 1, 1000)
    beats = val(int(clock[1]), 1, 256, True)
    unit = val(int(clock[2]), 1, 256, True)
    result = []
    for pos in positions:
        need(type(pos) is dict and pos.keys() <= {'bar', 'beat'}, 'Expected bar and optional beat')
        bar = val(pos.get('bar'), 1, 10000000, True)
        beat = val(pos.get('beat', 1), 1, beats + 1)
        need(beat < beats + 1, 'Beat outside this bar')
        result.append(((bar - 1) * beats + beat - 1) * 240 / (unit * bpm))
    return result


def locate(q):
    need(q.keys() <= {'op', 'source', 'source_sha256', 'positions', 'guids'}, 'Unknown location field')
    raw = read_project(local_rpp(q.get('source')))
    signature = sha(raw)
    need(q.get('source_sha256') == signature, 'Read the current RPP first')
    doc = Document(raw)
    result = dict(source_sha256=signature)
    if 'positions' in q:
        result.update(seconds=seconds(doc, q['positions']), origin='bar 1 beat 1 at project second 0')
    if 'guids' in q:
        guids = q['guids']
        need(type(guids) is list and 1 <= len(guids) <= 4096, 'Expected track or item GUIDs')
        index = {}
        for row in doc.idx.rows.values():
            if row.kind in ('track', 'clip') and 'guid' in row.values:
                index.setdefault(row.values['guid'], []).append(row)
        targets = []
        for guid in guids:
            rows = index.get(guid.upper(), []) if isinstance(guid, str) else []
            need(len(rows) == 1, 'Missing or ambiguous object. Query the new project.')
            row = rows[0]
            targets.append(dict(id=row.id, kind=row.kind, track=row.track, guid=row.values['guid']))
        result['targets'] = targets
    need(len(result) > 1, 'Provide positions or guids')
    return result
