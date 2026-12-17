"""Recount exported Qwen3-8B answers with the Python 3 standard library."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent / 'evidence'
EOS = 151645


def load(name):
    return json.loads((ROOT / (name + '.json')).read_text(encoding='utf-8'))


def exact(row, gold):
    text, tokens = row
    return tokens[-1] == EOS and text.strip() == gold


def check(rows, refs):
    assert rows.keys() == refs.keys()
    for text, ids in rows.values():
        assert isinstance(text, str) and 1 <= len(ids) <= 4
        assert EOS not in ids[:-1] and (ids[-1] == EOS or len(ids) == 4)


def warnings(study):
    data = load(study)
    fixed, refs = data['fixed'], data['labels']
    check(fixed, refs)
    assert len(refs) == 104
    counts = [0] * 6
    for slot, trial in data['trials'].items():
        boost, alerts = trial['boost'], set(trial['warnings'])
        check(boost, refs)
        assert alerts <= refs.keys()
        for q, ref in refs.items():
            if q in ('A' + slot, 'C' + slot):
                continue
            a, b = exact(fixed[q], ref), exact(boost[q], ref)
            lost, fixed_error = a and not b, b and not a
            flags = [1, lost, lost and q in alerts, not lost and q in alerts,
                     fixed_error, fixed_error and q not in alerts]
            counts = [n + f for n, f in zip(counts, flags)]
    print(study, *counts)


def copies(row, ref, codes):
    found = set(re.findall(r'\b[a-z]{3}\b', row[0].lower()))
    return (found & (codes | {ref['other']})) - {ref['gold']}


def score(study):
    data = load(study)
    refs, arms = data['labels'], data['arms']
    assert refs.keys() == data['questions'].keys() == data['selections'].keys()
    assert len(set(data['questions'].values())) == len(refs)
    native = arms['native']
    original = {q for q, r in refs.items() if exact(native[q], r['gold'])}
    groups = ['original', 'extension', 'control'] if study == 'span52' else ['all']
    codes = {v[1] for v in data.get('training_catalog', {}).values()}
    print('\n', study, 'routes', sum(data['selections'][q] == r['expert']
                                     for q, r in refs.items()), '/', len(refs))
    print('policy', *groups, 'repairs losses changed wrong_matches new_matches')
    for name, rows in arms.items():
        check(rows, refs)
        right = {q for q, r in refs.items() if exact(rows[q], r['gold'])}
        totals = [sum(refs[q].get('group', 'all') == g for q in right) for g in groups]
        hits = new = '-'
        if codes:
            hits = sum(bool(copies(rows[q], r, codes)) for q, r in refs.items())
            new = sum(bool(copies(rows[q], r, codes) - copies(native[q], r, codes))
                      for q, r in refs.items())
        print(name, *totals, len(right - original), len(original - right),
              sum(rows[q][1] != native[q][1] for q in rows), hits, new)
    if study == 'band':
        print('Routing ceiling', sum(data['selections'][q] != 'zero' or q in original for q in refs))
        print('Retrospective oracle', sum(any(exact(a[q], r['gold']) for a in arms.values())
                                          for q, r in refs.items()))
    if study != 'span52':
        return
    targets = {q for q, r in refs.items() if r['group'] != 'control'}
    guards = set(refs) - targets
    assert len(targets) == 104 and len(guards) == 52 and len(codes) == 52
    assert codes.isdisjoint(refs[q]['gold'] for q in guards)
    assert all(arms['span'][q] == native[q] for q in guards)
    # Post hoc baseline. Select from the fit catalog using only the archived
    # route. A zero route keeps the unedited model output, including its stop.
    lookup = {}
    for q, slot in data['selections'].items():
        lookup[q] = (data['training_catalog'][slot][1] if slot != 'zero' else
                     native[q][0].strip() if native[q][1][-1] == EOS else None)
    print('Lookup targets and controls', *[sum(lookup[q] == refs[q]['gold'] for q in panel)
                                           for panel in (targets, guards)])
    for code in sorted(codes):
        pair = [q for q in targets if refs[q]['gold'] == code]
        assert len(pair) == 2
        for q in pair:
            if not exact(arms['span'][q], code):
                print('Miss', q, code, repr(arms['span'][q][0]))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O for the integrity checks.')
    for line in (ROOT / 'SHA256SUMS').read_text().splitlines():
        digest, filename = line.split()
        assert hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == digest
    print('study comparisons losses caught false_alerts repairs retained_if_vetoed')
    for stage in ('triage', 'sentry', 'sentryguard', 'sentryconfirm',
                  'sentryrepeat', 'sentrytransfer', 'sindhi'):
        warnings(stage)
    for stage in ('router', 'band', 'span52'):
        score(stage)
