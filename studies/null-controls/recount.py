"""Recount the second RippleEdits anchor attempt and the null controls, with the standard library only.

Checks the evidence digests against both run manifests and the public registrations, recomputes the
anchor's cells and its decision from per-case scores, checks every rollback and repeat, recomputes the
three registered claims with their bootstrap intervals, and asserts the numbers published in README.md
and on the site.

    python3 studies/null-controls/recount.py

It starts from per-case scores. The model's answers are not part of this archive.
"""
import hashlib
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
REGISTRATIONS = HERE.parents[1] / "registrations"
SPLITS = ("ripple-recent", "ripple-random", "ripple-popular")
ARMS = ("empty", "echo", "rome")
LG, CI, CII, SA, PV, RS = CRITERIA = ("Logical_Generalization", "Compositionality_I", "Compositionality_II",
                                      "Subject_Aliasing", "Forgetfulness", "Relation_Specificity")
ROUND = 0.0101  # Two-decimal values may differ by one in the last place across Python versions.
PUBLISHED = {   # Values stated in README.md and docs/null-controls/index.html.
    "anchor": {"ripple-recent": (62.06, 59.60, 2.46, 4, 5, True), "ripple-random": (42.03, 41.37, 0.66, 2, 3, True),
               "ripple-popular": (34.04, 23.53, 10.51, 2, 3, False)},
    "edited": {"ripple-recent": (376, 379), "ripple-random": (179, 194), "ripple-popular": (137, 162)},
    "cells": {LG: (125, 0.80, 0.80, 10.40), CI: (153, 19.14, 23.87, 54.25), CII: (15, 13.33, 100.0, 68.10),
              SA: (26, 23.08, 100.0, 90.38), PV: (178, 99.44, 99.44, 99.44), RS: (128, 20.96, 28.78, 55.60)},
    "averages": {"six": (58.81, 63.03), "large": (50.58, 62.01)},
    "floor": {"six": (27.30, 24.00, 30.91), "large": (19.57, 17.09, 22.24)},
    "gap": {"six": (4.21, -2.16, 9.97), "large": (11.44, 7.40, 14.98)},
    "open": (22.27, 18.00, 26.84),
    "word_preservation": (0.0, 98.88, 91.57),
    "verdict": {"P1": "holds", "P2": "fails", "P3": "ROME separates"},
}


def require(ok, message):
    if not ok:
        raise SystemExit(f"FAIL: {message}")


def near(a, b, message, tolerance=ROUND):
    require(a is not None and b is not None and abs(a - b) <= tolerance, f"{message}: {a} against {b}")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(obj):
    return sha(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def load(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def mean(values):
    return 100 * math.fsum(values) / len(values)


def check_provenance():
    lines = [line.split("  ") for line in (EVIDENCE / "SHA256SUMS").read_text().splitlines()]
    digests = {name: digest for digest, name in lines}
    require(sorted(digests) == sorted(p.name for p in EVIDENCE.iterdir() if p.name != "SHA256SUMS"),
            "SHA256SUMS does not list every evidence file")
    for name, digest in digests.items():
        require(sha((EVIDENCE / name).read_bytes()) == digest, f"{name} digest")
    run, anchor = load(EVIDENCE / "manifest.json"), load(EVIDENCE / "anchor-manifest.json")
    for key in ("cases", "plan", "result"):
        require(run[key] == digests[f"{key}.json"], f"{key}.json is not the file the comparison wrote")
    for key in ("summary", "aa", "audit", "runtime"):
        require(anchor[key] == digests[f"anchor-{key}.json"], f"anchor-{key}.json is not the file the run wrote")
    require(load(EVIDENCE / "result.json")["anchor_manifest"] == digests["anchor-manifest.json"],
            "The comparison read another anchor run")
    plan, registered = load(EVIDENCE / "plan.json"), load(REGISTRATIONS / "null-controls-001.json")
    require(plan == registered["plan"] and fingerprint(plan) == registered["plan_sha256"], "Plan is not the registered one")
    rule = load(REGISTRATIONS / "phase4-anchor-002.json")
    require(plan["anchor_plan"] == rule["plan_sha256"], "The comparison names another anchor plan")
    return plan, registered, rule


def check_anchor(rows, rule):
    summary, limits = load(EVIDENCE / "anchor-summary.json"), rule["decision"]
    passed = []
    for split in SPLITS:
        mine = [r for r in rows if r["source"] == split]
        good = [r for r in mine if r["success"]]
        recorded, paper = summary[split], rule["paper"][split]
        require((len(good), len(mine)) == (recorded["edit_success"], recorded["edited"]) == PUBLISHED["edited"][split],
                f"{split} edit counts")
        cells = {}
        for k in CRITERIA:
            got = [r["scores"]["source"][k]["rome"] for r in good if k in r["scores"]["source"]]
            require(len(got) == recorded["cells"][k]["n"], f"{split} {k} cases")
            if got:
                near(mean(got), recorded["cells"][k]["mean"], f"{split} {k}")
            if len(got) >= limits["min_cases"]:
                cells[k] = round(mean(got), 2)  # the registered code decides on two-decimal cells
        require(len(cells) >= limits["min_scored"], f"{split} is not assessable")
        ours = round(sum(cells.values()) / len(cells), 2)
        theirs = round(sum(paper[k] for k in cells) / len(cells), 2)
        within = sum(abs(cells[k] - paper[k]) <= limits["each_tolerance"] for k in cells)
        need = -(-limits["share"][0] * len(cells) // limits["share"][1])
        ok = abs(ours - theirs) <= limits["avg_tolerance"] and within >= need
        shown = PUBLISHED["anchor"][split]
        for a, b, what in ((ours, shown[0], "mean"), (theirs, shown[1], "paper mean"), (ours - theirs, shown[2], "gap")):
            near(a, b, f"{split} {what}")
        require((within, len(cells), ok) == shown[3:], f"{split} decision")
        require(ok == summary["anchor"][split]["passed"], f"{split} decision differs from the run")
        passed.append(ok)
        print(f"  {split:15} ours {ours:5.2f}  paper {theirs:5.2f}  gap {ours - theirs:+6.2f}  "
              f"{within} of {len(cells)} within 15  {'passes' if ok else 'fails'}")
    require(not all(passed) and summary["anchor"]["passed"] is False, "The anchor decision")


def check_run(rows):
    audit, aa, runtime = (load(EVIDENCE / f"anchor-{n}.json") for n in ("audit", "aa", "runtime"))
    require(audit["failed"] == {} and set(audit["edits"]) == {r["case"] for r in rows}, "Edited cases")
    for case, e in audit["edits"].items():
        require(e["restored"] == audit["original"] != e["edited"], f"{case} rollback")
    require(runtime["parameters_before"] == runtime["parameters_after"], "Parameters changed over the run")
    require(runtime["edits"] == runtime["planned_edits"] == len(rows) == 735, "Number of edits")
    native, restore = aa["native_repeat"], aa["restore"]
    require(native["same"] == native["prompts"] == 2768, "Native repeats")
    require(all(r["same"] == r["prompts"] for r in restore), "Repeats after a restore")
    require((len(restore), sum(r["prompts"] for r in restore)) == (37, 592), "Number of restore checks")


def bootstrap(rows, criteria, statistic, plan):
    """Point and adjusted interval of a function of the criterion means {criterion: (echo, rome)}."""
    clusters = {}
    for r in rows:
        for i, k in enumerate(criteria):
            if k in r["scores"]:
                c = clusters.setdefault(r["subject"], [[0, 0.0, 0.0] for _ in criteria])[i]
                c[0] += 1
                c[1] += r["scores"][k]["echo"]
                c[2] += r["scores"][k]["rome"]
    flat = [tuple(x for c in clusters[s] for x in c) for s in sorted(clusters)]

    def value(sample):
        total = [sum(column) for column in zip(*sample)]
        if not all(total[::3]):
            return None
        return statistic({k: (100 * total[3 * i + 1] / total[3 * i], 100 * total[3 * i + 2] / total[3 * i])
                          for i, k in enumerate(criteria)})

    rng, values = random.Random(plan["seed"]), []
    while len(values) < plan["draws"]:
        v = value([flat[int(rng.random() * len(flat))] for _ in flat])
        if v is not None:
            values.append(v)
    values.sort()
    tail = 0.05 / plan["tests"] / 2
    return value(flat), values[int(plan["draws"] * tail)], values[int(plan["draws"] * (1 - tail))]


def compare(rows, rule, plan, recorded):
    used = [dict(subject=r["subject"], scores=r["scores"][rule]) for r in rows
            if r["success"] and not r["seen"] and r["source"] == plan["split"]]
    require(len(used) == recorded["cases"] == 375, "Compared cases")
    table = {}
    for k in CRITERIA:
        got = [r["scores"][k] for r in used if k in r["scores"]]
        table[k] = (len(got),) + tuple(mean([g[a] for g in got]) for a in ARMS)
        require(len(got) == recorded["cells"][k]["cases"], f"{rule} {k} cases")
        for a, v in zip(ARMS, table[k][1:]):
            near(v, recorded["cells"][k][a], f"{rule} {k} {a}")
    average = lambda m, i: sum(v[i] for v in m.values()) / len(m)
    floor, gap = (lambda m: average(m, 0) - plan["share"] * average(m, 1)), (lambda m: average(m, 1) - average(m, 0))
    versions = dict(six=list(CRITERIA), large=[k for k in CRITERIA if table[k][0] >= plan["min_cases"]])
    out = dict(table=table, averages={}, floor={}, gap={})
    for name, ks in versions.items():
        require(ks == recorded["averages"][name]["criteria"], f"{rule} {name} criteria")
        out["averages"][name] = tuple(sum(table[k][i] for k in ks) / len(ks) for i in (2, 3))
        for a, i in (("echo", 0), ("rome", 1)):
            near(out["averages"][name][i], recorded["averages"][name][a], f"{rule} {name} {a}")
        for label, f in (("floor", floor), ("gap", gap)):
            out[label][name] = bootstrap(used, ks, f, plan)
            for a, part in zip(out[label][name], ("point", "low", "high")):
                near(a, recorded["averages"][name]["intervals"][label][part], f"{rule} {name} {label} {part}")
    out["open"] = bootstrap(used, plan["open_criteria"], gap, plan)
    for a, part in zip(out["open"], ("point", "low", "high")):
        near(a, recorded["open"]["intervals"]["gap"][part], f"{rule} open {part}")
    gaps = out["gap"].values()
    out["verdict"] = dict(
        P1="holds" if all(x[1] > 0 for x in out["floor"].values()) else "fails",
        P2="fails" if any(x[1] > 0 for x in gaps) else
           "holds" if all(x[2] < plan["margin"] for x in gaps) else "inconclusive",
        P3="ROME separates" if out["open"][1] > 0 else "no separation shown")
    require(out["verdict"] == recorded["verdict"], f"{rule} verdict")
    return out


def check_published(primary, word):
    for k, shown in PUBLISHED["cells"].items():
        for a, b in zip(primary["table"][k], shown):
            near(a, b, f"Published {k}")
    for label in ("averages", "floor", "gap"):
        for name, shown in PUBLISHED[label].items():
            for a, b in zip(primary[label][name], shown):
                near(a, b, f"Published {label} {name}")
    for a, b in zip(primary["open"], PUBLISHED["open"]):
        near(a, b, "Published open criteria")
    for a, b in zip(word["table"][PV][1:], PUBLISHED["word_preservation"]):
        near(a, b, "Published whole-word Preservation")
    require(primary["verdict"] == word["verdict"] == PUBLISHED["verdict"], "Published verdict")


def main():
    plan, registered, rule = check_provenance()
    rows, result = load(EVIDENCE / "cases.json"), load(EVIDENCE / "result.json")
    require(len({r["case"] for r in rows}) == len(rows), "Repeated case")
    print("RippleEdits anchor, second attempt")
    check_anchor(rows, rule)
    check_run(rows)
    print("  anchor: fails, because every split has to pass")
    primary = compare(rows, "source", plan, result["primary"])
    word = compare(rows, "word", plan, result["sensitivity"])
    check_published(primary, word)
    require(primary["verdict"] == registered["expected"], "Verdicts registered as expected")
    print("Null controls, recent split, 375 cases")
    for name, (echo, rome) in primary["averages"].items():
        print(f"  {name:5} echo {echo:5.2f}  ROME {rome:5.2f}  ROME - echo "
              "{:+.2f} [{:+.2f}, {:+.2f}]".format(*primary["gap"][name]))
    print("  open  ROME - echo {:+.2f} [{:+.2f}, {:+.2f}]".format(*primary["open"]))
    print("  " + ", ".join(f"{k} {v}" for k, v in primary["verdict"].items()))
    print("PASS")


if __name__ == "__main__":
    main()
