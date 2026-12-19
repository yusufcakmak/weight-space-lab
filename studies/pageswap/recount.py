"""Recount PageSwap-001 from the exported answers with the Python 3 standard library.

Rebuilds every number in the study page: the five frozen criteria, the target
tables under both scorers, the pattern table, the rule program, the Span52
controls, general-text loss, reversibility and the A-A replay. Exits with an
assertion error if any published number differs.
"""
from pathlib import Path
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE / 'evidence'
SPAN52 = HERE.parent / 'span52' / 'evidence' / 'span52.json'
TASKS = ('sql', 'math')
PROMPTS = ('instruction', 'one_shot', 'three_shot')
SEEDS = (1001, 1002, 1003, 1004, 1005)
ID_COLUMN = {  # table -> id column, for the SQL rule program
    'sales': 'product_name', 'employees': 'full_name', 'flights': 'flight_code', 'repos': 'repo_name',
    'orders': 'order_id', 'sensors': 'device_id', 'movies': 'title', 'patients': 'patient_id',
    'accounts': 'acct_no', 'shipments': 'tracking_id', 'invoices': 'invoice_id', 'books': 'isbn',
    'tickets': 'ticket_id', 'vehicles': 'vin', 'courses': 'course_code'}
SCAFFOLDS = (('Task: ', '\nResponse:\n'), ('Request: ', '\nAnswer:\n'))


def load(name):
    data = (ROOT / name).read_bytes()
    return json.loads(data)


def check_hashes():
    for line in (ROOT / 'SHA256SUMS').read_text().splitlines():
        sha, name = line.split('  ')
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha, name


# Scorers -------------------------------------------------------------------

def source_score(task, text, gold):
    """The criterion of the published evaluation script, on decoded text."""
    pred, gt = text.strip(), gold.strip()
    if task == 'sql':
        line = pred.splitlines()[0].strip() if pred else ''
        try:
            obj = json.loads(line)
        except ValueError:
            return False
        return isinstance(obj, dict) and obj == json.loads(gt)
    tags = all(t in pred for t in ('[STEP 1]', '[STEP 2]', '[CHECK]', '[RESULT]'))
    a, b = (re.search(r'\[RESULT\]\s*([^\n]+)', s) for s in (pred, gt))
    return bool(tags and a and b and a.group(1).strip() == b.group(1).strip())


def exact(row, gold):
    """Framework exact: a normal stop and the trimmed text equals the trimmed gold."""
    text, _, stop = row
    return stop and text.strip() == gold.strip()


# Rule program ---------------------------------------------------------------

SQL = [
    (0, r'List the top (\d+) (\w+) by (\w+) where (\w+) is (\S+)\.'),
    (1, r'Compute total (\w+) per (\w+) in (\w+) for (\w+) = (\S+)\.'),
    (2, r'Count records in (\w+) with (\w+) equal to (\S+) and (\w+) greater than (\d+)\.'),
    (3, r'Find average (\w+) grouped by (\w+) in (\w+), returning the top (\d+)\.'),
    (4, r'Show (\w+) and (\w+) from (\w+) where (\w+) is (\S+) and (\w+) >= (\d+), limit (\d+)\.'),
]
MATH = [
    (0, r'Calculate the total cost of (\d+) \w+ at \$(\d+) each plus (\d+)% tax\.'),
    (1, r'Solve for x: (\d+)x \+ (\d+) = (\d+)\.'),
    (2, r'A system outputs (\d+) \w+ per hour for (\d+) hours plus a (\d+) \w+ burst\. Find the total\.'),
    (3, r'Find the area and perimeter of a (\d+) by (\d+) rectangle\.'),
    (4, r'Evaluate \((\d+) \+ (\d+)\) - (\d+) and verify the result\.'),
]


def fmt(x):
    return f'{int(x)}' if x.is_integer() else f'{x:.2f}'


def rule(task, prompt):
    ask = next((prompt[len(h):-len(t)] for h, t in SCAFFOLDS if prompt.startswith(h) and prompt.endswith(t)), None)
    if ask is None:
        return None
    if task == 'sql':
        q = lambda v: v if v.isdigit() else f"'{v}'"
        for pat, rx in SQL:
            m = re.fullmatch(rx, ask)
            if not m:
                continue
            g = m.groups()
            if pat == 0:
                lim, tbl, num, filt, fv = g
                sql = f'SELECT {ID_COLUMN.get(tbl, "id")}, {num} FROM {tbl} WHERE {filt} = {q(fv)} ORDER BY {num} DESC LIMIT {lim};'
            elif pat == 1:
                num, cat, tbl, filt, fv = g
                sql = f'SELECT {cat}, SUM({num}) AS total_{num} FROM {tbl} WHERE {filt} = {q(fv)} GROUP BY {cat} ORDER BY total_{num} DESC;'
            elif pat == 2:
                tbl, cat, cv, num, th = g
                sql = f"SELECT COUNT(*) AS match_count FROM {tbl} WHERE {cat} = '{cv}' AND {num} > {th};"
            elif pat == 3:
                num, cat, tbl, lim = g
                sql = f'SELECT {cat}, AVG({num}) AS avg_{num} FROM {tbl} GROUP BY {cat} ORDER BY avg_{num} DESC LIMIT {lim};'
            else:
                idc, num, tbl, cat, cv, _, th, lim = g
                sql = f"SELECT {idc}, {num} FROM {tbl} WHERE {cat} = '{cv}' AND {num} >= {th} ORDER BY {num} DESC LIMIT {lim};"
            return json.dumps({'mode': 'SQL', 'table': tbl, 'sql': sql, 'read_only': True}, ensure_ascii=True) + '\n'
        return None
    for pat, rx in MATH:
        m = re.fullmatch(rx, ask)
        if not m:
            continue
        v = [int(x) for x in m.groups()]
        if pat == 0:
            qty, price, tax = v
            sub = qty * price
            t = sub * tax / 100.0
            return (f'[STEP 1] Subtotal = {qty} * {price} = {sub}\n[STEP 2] Tax = {sub} * {tax}/100 = {fmt(t)}\n'
                    f'[CHECK] {sub} + {fmt(t)} = {fmt(sub + t)}\n[RESULT] {fmt(sub + t)}\n')
        if pat == 1:
            a, b, rhs = v
            c = (rhs - b) // a
            return (f'[STEP 1] Subtract {b}: {a}x = {rhs} - {b} = {rhs - b}\n[STEP 2] Divide by {a}: x = {rhs - b} / {a} = {c}\n'
                    f'[CHECK] {a} * {c} + {b} = {rhs}\n[RESULT] {c}\n')
        if pat == 2:
            rate, hrs, extra = v
            d = rate * hrs + extra
            return (f'[STEP 1] Base output = {rate} * {hrs} = {rate * hrs}\n[STEP 2] Add burst = {rate * hrs} + {extra} = {d}\n'
                    f'[CHECK] ({d} - {extra}) / {hrs} = {rate}\n[RESULT] {d}\n')
        if pat == 3:
            w, h = v
            return (f'[STEP 1] Area = {w} * {h} = {w * h}\n[STEP 2] Perimeter = 2 * ({w} + {h}) = {2 * (w + h)}\n'
                    f'[CHECK] {w * h} / {w} = {h}\n[RESULT] area={w * h}, perimeter={2 * (w + h)}\n')
        x, y, z = v
        return (f'[STEP 1] Sum = {x} + {y} = {x + y}\n[STEP 2] Subtract {z}: {x + y} - {z} = {x + y - z}\n'
                f'[CHECK] {x + y - z} + {z} = {x + y}\n[RESULT] {x + y - z}\n')
    return None


# Counting -------------------------------------------------------------------

def subsets(v):
    p, t = v['panel'], v['task']
    out = [f'{t}:{p}']
    if p == 'T':
        out.append(f'{t}:T-{"reported" if v.get("reported") else "unreported"}')
    if p.startswith('F-'):
        out.append(f'{t}:F')
    if 'pattern' in v:
        out.append(f'{t}:{p}:pattern{v["pattern"]}')
    return out


def correct(item, row, gold, scorer):
    if item['task'] == 'span52':
        return exact(row, gold)
    return source_score(item['task'], row[0], gold) if scorer == 'source' else exact(row, gold)


def recount():
    check_hashes()
    items, labels, answers = load('prompts.json')['items'], load('labels.json'), load('answers.json')
    native = answers['native']
    for arm, rows in answers.items():
        assert rows.keys() <= items.keys(), arm
        for text, ids, stop in rows.values():
            assert isinstance(text, str) and all(isinstance(i, int) for i in ids) and isinstance(stop, bool)
    tables = {}
    for arm, rows in answers.items():
        for k, row in rows.items():
            v = items[k]
            base = native.get(k)
            for scorer in (('span52',) if v['task'] == 'span52' else ('source', 'exact')):
                b = correct(v, row, labels[k], scorer)
                a = correct(v, base, labels[k], scorer) if base and arm != 'native' else None
                for sub in subsets(v):
                    c = tables.setdefault((arm, sub, scorer), dict(n=0, correct=0, losses=0, repairs=0, changed=0))
                    c['n'] += 1
                    c['correct'] += b
                    if a is not None:
                        c['losses'] += a and not b
                        c['repairs'] += b and not a
                        c['changed'] += row[1] != base[1]
    rules = {}
    for k, v in items.items():
        if v['task'] in TASKS:
            for sub in subsets(v):
                c = rules.setdefault(sub, dict(n=0, correct=0))
                c['n'] += 1
                c['correct'] += rule(v['task'], v['text']) == labels[k]
    return items, labels, answers, tables, rules


def get(tables, arm, sub, scorer='source', field='correct'):
    return tables.get((arm, sub, scorer), {}).get(field, 0)


def criteria(answers, tables):
    native = answers['native']
    out = {}
    for t in TASKS:
        restored = answers['restored-' + t]
        out[t] = dict(
            adapter_T=get(tables, t, f'{t}:T'),
            best_random_T=max(get(tables, f'random-{t}-{s}', f'{t}:T') for s in SEEDS),
            best_prompt_T=max(get(tables, a, f'{t}:T') for a in PROMPTS),
            adapter_F=get(tables, t, f'{t}:F'),
            best_prompt_F=max(get(tables, a, f'{t}:F') for a in PROMPTS),
            span52_losses=get(tables, t, 'span52:span52', 'span52', 'losses'),
            span52_repairs=get(tables, t, 'span52:span52', 'span52', 'repairs'),
            restored=(sum(r[1] == native[k][1] for k, r in restored.items()), len(restored)))
        c = out[t]
        c['ok'] = (c['adapter_T'] > c['best_random_T'] and c['adapter_T'] > c['best_prompt_T']
                   and c['adapter_F'] > c['best_prompt_F'] and c['span52_losses'] == 0
                   and c['restored'][0] == c['restored'][1])
    return out


def span52_reproduced(answers):
    archived = json.loads(SPAN52.read_text(encoding='utf-8'))['arms']['native']
    rows = {k[4:]: r for k, r in answers['native'].items() if k.startswith('s52-')}
    return sum(archived[q][1] == r[1] for q, r in rows.items()), len(rows)


def general():
    data = load('general.json')
    base = data['native']
    out = {}
    for t in TASKS:
        rows = data[t]
        out[t] = dict(native=sum(base.values()) / len(base), adapter=sum(rows.values()) / len(rows),
                      worse_by_5pct=sum(rows[k] > base[k] + 0.04879 for k in rows))
    return out


def aa(answers):
    """A-A replay with identical batches: native twice and each restored job, 396 sequences and 24 passage losses."""
    data = load('aa.json')
    jobs, losses = data['ids'], data['general']
    digest = lambda ids: hashlib.sha256(json.dumps(ids, separators=(',', ':')).encode()).hexdigest()[:16]
    out = {job: sum(h == jobs['native'][k] for k, h in jobs[job].items()) + sum(v == losses['native'][k] for k, v in losses[job].items())
           for job in ('native-repeat', 'restored-sql', 'restored-math')}
    out['n'] = len(jobs['native']) + len(losses['native'])
    out['native_matches_001'] = sum(digest(answers['native'][k][1]) == h for k, h in jobs['native'].items())
    out['adapters_match_001'] = {t: sum(digest(answers[t][k][1]) == h for k, h in jobs[t].items()) for t in TASKS}
    return out


def main():
    items, labels, answers, tables, rules = recount()
    crit = criteria(answers, tables)
    print('Criteria', json.dumps(crit, sort_keys=True))
    assert crit['sql'] == dict(adapter_T=30, best_random_T=0, best_prompt_T=38, adapter_F=43, best_prompt_F=55,
                               span52_losses=5, span52_repairs=5, restored=(253, 268), ok=False)
    assert crit['math'] == dict(adapter_T=36, best_random_T=0, best_prompt_T=51, adapter_F=21, best_prompt_F=48,
                                span52_losses=5, span52_repairs=6, restored=(253, 268), ok=False)
    panels = {'sql': ('T-reported', 'T-unreported', 'F-schema', 'F-wording'),
              'math': ('T-reported', 'T-unreported', 'F-schema', 'F-wording', 'seen')}
    expected = {
        'sql': [(21, 0, 6, 19, 12, 12, 21), (27, 0, 10, 19, 18, 18, 27), (32, 3, 13, 29, 23, 23, 32), (32, 0, 13, 26, 20, 5, 32)],
        'math': [(23, 0, 16, 23, 12, 7, 23), (39, 1, 22, 28, 24, 19, 39), (32, 0, 22, 24, 21, 18, 32), (32, 0, 19, 24, 0, 0, 32),
                 (2, 0, 0, 1, 1, 1, 2)]}
    for t in TASKS:
        print(f'{t}: n instruction one_shot three_shot adapter (exact) rules')
        for p, want in zip(panels[t], expected[t]):
            sub = f'{t}:{p}'
            row = (rules[sub]['n'], *(get(tables, a, sub) for a in PROMPTS), get(tables, t, sub),
                   get(tables, t, sub, 'exact'), rules[sub]['correct'])
            print(' ', p, *row)
            assert row == want, (sub, row)
            assert get(tables, 'native', sub) == 0 and all(get(tables, a, sub, 'exact') == 0 for a in PROMPTS)
    pattern = {'sql': [(10, 0, 2), (8, 2, 8), (10, 10, 9), (8, 6, 8), (12, 12, 12)],
               'math': [(21, 12, 21), (8, 3, 8), (7, 3, 7), (11, 3, 0), (15, 15, 15)]}
    for t in TASKS:
        for i, want in enumerate(pattern[t]):
            sub = f'{t}:T:pattern{i}'
            row = (rules[sub]['n'], get(tables, t, sub), max(get(tables, a, sub) for a in PROMPTS))
            assert row == want, (sub, row)
    print('Pattern table matches')
    cross = {t: get(tables, t, f'{o}:T') + get(tables, t, f'{o}:F') for t, o in (('sql', 'math'), ('math', 'sql'))}
    assert cross == {'sql': 0, 'math': 0}
    changed = {t: get(tables, t, 'span52:span52', 'span52', 'changed') for t in TASKS}
    native52 = get(tables, 'native', 'span52:span52', 'span52')
    print('Span52 native correct', native52, 'changed', changed)
    assert native52 == 57 and changed == {'sql': 48, 'math': 42}
    rep = span52_reproduced(answers)
    print('Span52 native reproduces the archive', rep)
    assert rep == (156, 156)
    gen = general()
    print('General text', json.dumps(gen))
    assert [gen[t]['worse_by_5pct'] for t in TASKS] == [2, 1]
    assert [round(gen[t][k], 4) for t in TASKS for k in ('native', 'adapter')] == [1.5638, 1.5704, 1.5638, 1.5702]
    replay = aa(answers)
    print('A-A replay', json.dumps(replay))
    assert replay == {'native-repeat': 420, 'restored-sql': 420, 'restored-math': 420, 'n': 420,
                      'native_matches_001': 396, 'adapters_match_001': {'sql': 396, 'math': 396}}
    print('PageSwap-001 recount OK')


if __name__ == '__main__':
    main()
