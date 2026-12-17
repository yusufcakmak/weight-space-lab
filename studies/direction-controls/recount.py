"""Recompute descriptive comparisons with the Python standard library."""
import hashlib
import json
import math
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
STUDY = ROOT.parents[1] / "experiments/lexicon-replication"
PLAN = "e2e3547791304207eb6bc09a75479d9c9777ef66612e227caea5cad3c3ed2b9c"
DATA = "d6c738448c15750f59c4686cca80c45c607564f4de9e2ae47b6b821c636fd085"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(path, digest):
    raw = path.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == digest, "Digest mismatch for " + path.name)
    return json.loads(raw)


def recount():
    plan = read(ROOT / "plan.json", PLAN)
    raw = read(ROOT / "records.json", DATA)
    key = read(STUDY / "key.json", plan["inputs"]["lexicon-replication/key.json"])
    answers, scores = raw["answers"], raw["scores"]
    bank = plan["bank"]
    check(set(answers) == set(plan["order"]) and len(key) == 156, "Wrong panel")
    panels = {k: [u for u in key if u[0] in v] for k, v in plan["panels"].items()}
    target = panels["targets"]
    check(set(bank) == {key[u] for u in target} and len(set(bank.values())) == 26, "Bank")
    check(set(scores) == {"native", "fixed"} and all(set(z) == set(target) for z in scores.values()), "Scores")
    check(all(len(v) == 52 for v in panels.values()), "Panel count")
    correct = {}
    for k, rows in answers.items():
        check(rows.keys() == key.keys(), "Missing IDs")
        correct[k] = {}
        for u, (ids, text) in rows.items():
            check(1 <= len(ids) <= 4 and 151645 not in ids[:-1] and
                  (ids[-1] == 151645 or len(ids) == 4), "Token sequence")
            if k in ("zero", "replay") or u[0] in "BD":
                check(rows[u] == answers["native"][u], "Rollback or gate")
            correct[k][u] = ids[-1] == 151645 and text.strip() == key[u]
    for k, h in plan["historical_ids"].items():
        ids = {u: r[0] for u, r in answers[k].items()}
        encoded = json.dumps(ids, indent=2, sort_keys=True) + "\n"
        check(hashlib.sha256(encoded.encode()).hexdigest() == h, "Original tokens")
    all_results = {}
    for name, prompts in panels.items():
        stats = {}
        for k in plan["order"]:
            a, b = correct["fixed"], correct[k]
            stats[k] = [sum(b[u] for u in prompts),
                        sum(b[u] and not a[u] for u in prompts),
                        sum(a[u] and not b[u] for u in prompts)]
        all_results[name] = stats
    by_group = {}
    for u in target:
        a, b = [correct[k][u] for k in ("native", "fixed")]
        x, y = [(answers[k][u][1].strip(), answers[k][u][0][-1] == 151645)
                for k in ("native", "fixed")]
        group = (("retained" if b else "lost") if a else "repaired" if b else
                 "unchanged" if x == y else "changed")
        pair = []
        for k in ("native", "fixed"):
            row = scores[k][u]
            check(set(row) == set(bank) and all(len(t) == 2 and
                  all(math.isfinite(p) and p <= 0 for p in t) for t in row.values()), "Log probabilities")
            sums = {c: math.fsum(t) for c, t in row.items()}
            gold = sums.pop(key[u])
            pair.append([max(sums.values()) - gold, 1 + sum(v > gold for v in sums.values())])
        by_group.setdefault(group, {})[u] = pair
    gaps = {k: [len(rows), *[median(z[i][0] for z in rows.values()) for i in (0, 1)],
                sum(z[1][0] < z[0][0] for z in rows.values())] for k, rows in by_group.items()}
    # Both members of each adjacent-length pair appear in exactly one omitted set per contrast.
    matches, discordant = [], []
    for j in range(3):
        left, right = [k + str(j) for k in ("left", "right")]
        l, r = (set(plan["vectors"][k]["removed"]) for k in (left, right))
        check(len(l) == len(r) == 6 and not l & r, "Pair overlap")
        discordant.extend(u for u in target if key[u] in l | r and correct[left][u] != correct[right][u])
        by_state = [(correct[left if key[u] in l else right][u],
                     correct[right if key[u] in l else left][u]) for u in target if key[u] in l | r]
        check(len(by_state) == 24, "Wrong matched count")
        matches.append([sum(a for a, b in by_state), sum(b for a, b in by_state),
                        sum(a and not b for a, b in by_state), sum(b and not a for a, b in by_state)])
    coverage = dict(disagreements=len(discordant), prompts=len(set(discordant)),
                    mappings=len({key[u] for u in discordant}))
    restricted = {}
    for i, arm in enumerate(("native", "fixed")):
        gaps_i = [row[i][0] for group in by_group.values() for row in group.values()]
        outside = sum(not correct[arm][u] and answers[arm][u][1].strip() not in bank for u in target)
        restricted[arm] = dict(strict=sum(x < 0 for x in gaps_i), tied=gaps_i.count(0), outside=outside)
    return dict(panels=all_results, gaps=gaps, matched=matches, details=by_group,
                coverage=coverage, restricted=restricted)


if __name__ == "__main__":
    result = recount()
    result.pop("details")
    print(json.dumps(result, indent=2))
