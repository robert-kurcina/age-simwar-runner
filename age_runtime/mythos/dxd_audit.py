"""Private DXD evidence collection and reviewer arithmetic, not adjudication.

Manual journals are append-only, single-writer experimental records. Native
references point into verified checkpoints rather than copying their receipts.
No report or journal is part of a GM or player packet.
"""
import json
import re
from collections import Counter
from pathlib import Path

FAMILIES = ('test', 'physical', 'psychological', 'resources', 'recovery',
            'relationships', 'advancement', 'capabilities')
APPLICABILITY = ('required', 'discretionary', 'not_applicable', 'unknown')
INVOCATION = ('correct', 'wrong', 'omitted', 'unknown', 'unsupported', 'not_applicable')
ASSESSMENT = ('correct', 'error', 'unknown', 'not_applicable')


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _fields(record, required, optional=()):
    if not isinstance(record, dict) or not set(required) <= record.keys() <= set(required) | set(optional):
        raise ValueError('invalid record fields')


def _pins(pins):
    if not isinstance(pins, dict) or not pins or any(
        not _text(k) or not isinstance(v, str) or not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', v)
        for k, v in pins.items()
    ):
        raise ValueError('immutable source revision/digest pins required')


def _source(record, pins):
    if not _text(record['source']) or record['source'] not in pins or not _text(record['anchor']):
        raise ValueError('pinned source and rule anchor required')


def _line(record):
    return json.dumps(record, ensure_ascii=False, allow_nan=False, sort_keys=True) + '\n'


def initialize(path, *, session, sources, options):
    """Create manual evidence journal; options records actual selected rules."""
    _pins(sources)
    if not _text(session) or not isinstance(options, dict):
        raise ValueError('session and options required')
    record = _line({'kind': 'launch', 'session': session, 'sources': sources, 'options': options})
    with Path(path).open('x', encoding='utf-8') as out:
        out.write(record)


def _plan(record, pins):
    _fields(record, ('kind', 'case_id', 'exchange', 'actors', 'source', 'anchor',
                     'family', 'procedure', 'mode', 'inputs', 'stakes'))
    _source(record, pins)
    if (any(not _text(record[k]) for k in ('case_id', 'exchange', 'procedure', 'stakes'))
            or record['family'] not in FAMILIES
            or record['mode'] not in ('test', 'certain', 'other')
            or not isinstance(record['actors'], list) or not record['actors']
            or not all(_text(a) for a in record['actors']) or not isinstance(record['inputs'], dict)):
        raise ValueError('invalid prospective adjudication')


def _result(record, plan):
    _fields(record, ('kind', 'case_id', 'status', 'result', 'state_delta', 'evidence'), ('dice',))
    if (record['status'] not in ('resolved', 'interrupted', 'unsupported')
            or not isinstance(record['result'], dict) or not record['result']
            or not isinstance(record['state_delta'], dict) or not _text(record['evidence'])):
        raise ValueError('invalid adjudication result')
    if plan['mode'] == 'test' and record['status'] == 'resolved' and not record.get('dice'):
        raise ValueError('resolved Test requires actual dice receipt')
    if 'dice' in record and (plan['mode'] != 'test' or not isinstance(record['dice'], (list, dict))
                             or not record['dice']):
        raise ValueError('invalid dice receipt')


def _read(path):
    content = Path(path).read_text(encoding='utf-8')
    if content and not content.endswith('\n'):
        raise ValueError('incomplete journal line; preserve and review before appending')
    records = [json.loads(line) for line in content.splitlines()]
    if not records:
        raise ValueError('empty journal')
    launch = records[0]
    _fields(launch, ('kind', 'session', 'sources', 'options'))
    if launch['kind'] != 'launch' or not _text(launch['session']) or not isinstance(launch['options'], dict):
        raise ValueError('invalid launch record')
    _pins(launch['sources'])
    plans, results = {}, {}
    for row in records[1:]:
        if not isinstance(row, dict) or not _text(row.get('case_id')):
            raise ValueError('invalid case record')
        identity = row['case_id']
        if row.get('kind') == 'plan' and identity not in plans:
            _plan(row, launch['sources'])
            plans[identity] = row
        elif row.get('kind') == 'result' and identity in plans and identity not in results:
            _result(row, plans[identity])
            results[identity] = row
        else:
            raise ValueError('duplicate or out-of-order adjudication')
    return launch, plans, results


def append(path, record):
    """Record prospective plan before resolution, then actual result; no overwrite."""
    launch, plans, results = _read(path)
    if not isinstance(record, dict) or not _text(record.get('case_id')):
        raise ValueError('invalid case record')
    identity = record['case_id']
    if record.get('kind') == 'plan' and identity not in plans:
        _plan(record, launch['sources'])
    elif record.get('kind') == 'result' and identity in plans and identity not in results:
        _result(record, plans[identity])
    else:
        raise ValueError('duplicate or out-of-order adjudication')
    line = _line(record)
    with Path(path).open('a', encoding='utf-8') as out:
        out.write(line)


def journal_status(path):
    _, plans, results = _read(path)
    return {'planned': len(plans), 'recorded': len(results),
            'pending': sorted(plans.keys() - results.keys())}


def native_references(checkpoint):
    """Index actual existing receipts after native replay, without duplicating them."""
    from age_runtime.mythos import admission, mythos
    state = mythos.read(Path(checkpoint))
    with admission.bind(state['scenario']):
        mythos.verify(state)
    refs = {}
    for label, rows in (('history', state['history']), ('dxd/tests', state['dxd']['tests']),
                        ('dxd/memory_edits', state['dxd']['memory_edits'])):
        for i, row in enumerate(rows):
            refs[f'{label}/{i}'] = mythos.digest(row)
    return {'scenario': state['scenario'], 'source': state['source'],
            'revision': mythos.digest(state), 'references': refs}


def _opportunity(row, pins):
    _fields(row, ('id', 'family', 'stratum', 'source', 'anchor', 'evidence', 'basis',
                  'applicability', 'invocation', 'execution', 'continuity'),
            ('correction', 'failure', 'severity', 'cascade_of'))
    _source(row, pins)
    if (any(not _text(row[k]) for k in ('id', 'stratum', 'basis'))
            or row['family'] not in FAMILIES or row['applicability'] not in APPLICABILITY
            or row['invocation'] not in INVOCATION or row['execution'] not in ASSESSMENT
            or row['continuity'] not in ASSESSMENT or not isinstance(row['evidence'], list)
            or not row['evidence'] or not all(_text(e) for e in row['evidence'])
            or any(not _text(row[k]) for k in ('correction', 'failure', 'severity', 'cascade_of') if k in row)):
        raise ValueError('invalid opportunity assessment')
    invoked = row['invocation'] in ('correct', 'wrong')
    if (not invoked and row['execution'] in ('correct', 'error')
            or row['applicability'] == 'required' and row['invocation'] == 'not_applicable'
            or row['applicability'] == 'required' and invoked and row['execution'] == 'not_applicable'):
        raise ValueError('inconsistent required-procedure assessment')


def _measure(rows):
    required = [r for r in rows if r['applicability'] == 'required']
    executed = [r for r in required if r['invocation'] in ('correct', 'wrong')
                and r['execution'] in ('correct', 'error')]
    complete = [r for r in required if r['invocation'] == 'correct' and r['execution'] == 'correct'
                and r['continuity'] in ('correct', 'not_applicable')]
    continuity = [r for r in required if r['continuity'] in ('correct', 'error')]
    complete_ids = {r['id'] for r in complete}
    errors = [r['id'] for r in required if r['invocation'] != 'unsupported' and
              (r['invocation'] in ('wrong', 'omitted') or r['execution'] == 'error'
               or r['continuity'] == 'error')]
    unsupported = [r['id'] for r in required if r['invocation'] == 'unsupported']
    classified = complete_ids | set(errors) | set(unsupported)
    return {'applicability': dict(Counter(r['applicability'] for r in rows)),
            'required_invocation': dict(Counter(r['invocation'] for r in required)),
            'required_execution': dict(Counter(r['execution'] for r in required)),
            'required_continuity': dict(Counter(r['continuity'] for r in required)),
            'invocation_coverage': [sum(r['invocation'] == 'correct' for r in required), len(required)],
            'execution_fidelity': [sum(r['execution'] == 'correct' for r in executed), len(executed)],
            'end_to_end_fidelity': [len(complete), len(required)],
            'consequence_continuity': [sum(r['continuity'] == 'correct' for r in continuity), len(continuity)],
            'corrected': [r['id'] for r in complete if r.get('correction')],
            'escaped_errors': errors, 'unsupported': unsupported,
            'unresolved_required': [r['id'] for r in required if r['id'] not in classified],
            'unknown_applicability': [r['id'] for r in rows if r['applicability'] == 'unknown'],
            'discretionary_errors': [r['id'] for r in rows if r['applicability'] == 'discretionary'
                and (r['invocation'] == 'wrong' or r['execution'] == 'error' or r['continuity'] == 'error')]}


def report(*, sources, opportunities):
    """Aggregate explicit reviewer judgments; fractions are verified coverage, not inferred truth."""
    _pins(sources)
    if not isinstance(opportunities, list):
        raise ValueError('opportunities must be a list')
    ids = set()
    for row in opportunities:
        _opportunity(row, sources)
        if row['id'] in ids or ('cascade_of' in row and row['cascade_of'] not in ids):
            raise ValueError('duplicate opportunity or unknown earlier cascade')
        ids.add(row['id'])
    return {'overall': _measure(opportunities),
            'by_family': {key: _measure([r for r in opportunities if r['family'] == key])
                          for key in sorted({r['family'] for r in opportunities})},
            'by_stratum': {key: _measure([r for r in opportunities if r['stratum'] == key])
                           for key in sorted({r['stratum'] for r in opportunities})}}
