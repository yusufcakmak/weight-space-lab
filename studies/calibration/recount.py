"""Recount Calibration-001 from the exported scores, with the standard library only.

Checks the evidence digests, rebuilds the exact bytes of the verified score files,
rederives the record sets and the arm B sample, checks every rollback and every
pre-edit check, recomputes every metric and both acceptance rules, and asserts
the numbers published in README.md and on the site.

    python3 studies/calibration/recount.py [--counterfact path/to/counterfact.json]

With --counterfact the script also rebuilds the scored prompts from the dataset
and checks them against the request digests that both plans froze.
"""
import argparse
import hashlib
import json
import math
import random
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
METRICS = ("ES", "EM", "PS", "PM", "NS", "NM")
COUNTS = (1, 2, 10)
PUBLISHED = {  # Rounded values stated in README.md and docs/calibration/index.html.
    "A": dict(ES=22.12, EM=-4.85, PS=24.65, PM=-4.05, NS=78.21, NM=5.07, S=30.44, n=7419),
    "B": dict(ES=99.75, EM=97.65, PS=95.50, PM=62.05, NS=75.30, NM=4.72, S=88.82, n=400),
    "B_interval": dict(ES=(-0.66, 0.16), EM=(-1.07, 0.58), PS=(-2.37, 0.57), PM=(-3.69, 2.38),
                       NS=(-2.47, 2.27), NM=(-0.28, 1.32)),
    "B_before": dict(ES=22.25, PS=23.62, NS=78.42),
}


def require(ok, message):
    if not ok:
        raise SystemExit(f"FAIL: {message}")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    """The framework's run-file encoding."""
    return (json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2) + "\n").encode()


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def load(name):
    return json.loads((EVIDENCE / name).read_bytes(), object_pairs_hook=unique)


def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def expand(raw):
    """Scores were computed in float32. Shortest float32 decimals map back to the exact values in the run."""
    return {k: [[f32(a), f32(b)] for a, b in rows] for k, rows in raw.items()}


def check_digests():
    lines = (EVIDENCE / "SHA256SUMS").read_text().splitlines()
    names = sorted(p.name for p in EVIDENCE.iterdir() if p.name != "SHA256SUMS")
    require(sorted(line.split("  ")[1] for line in lines) == names, "SHA256SUMS does not list every evidence file")
    for line in lines:
        digest, name = line.split("  ")
        require(sha((EVIDENCE / name).read_bytes()) == digest, f"{name} digest")


def same(expected, actual, path):
    """Exact structure, counts and flags. Floats may differ only by roundoff. The runs used
    Python 3.12, whose sum() of floats is compensated. Python 3.11 and earlier, or another libm
    for math.exp, can move the last bits of a mean."""
    require(type(actual) is type(expected), f"{path}: type")
    if isinstance(expected, dict):
        require(expected.keys() == actual.keys(), f"{path}: keys")
        for k in expected:
            same(expected[k], actual[k], f"{path}.{k}")
    elif isinstance(expected, list):
        require(len(expected) == len(actual), f"{path}: length")
        for i, (e, a) in enumerate(zip(expected, actual)):
            same(e, a, f"{path}[{i}]")
    elif isinstance(expected, float):
        require(math.isfinite(actual) and math.isclose(expected, actual, rel_tol=1e-12, abs_tol=1e-12),
                f"{path}: {actual!r} differs from the run's {expected!r} by more than roundoff")
    else:
        require(expected == actual, f"{path}: {actual!r} differs from the run's {expected!r}")


def record_scores(rows):
    """Per-record scores from 13 (new NLL, true NLL) pairs: 1 rewrite, 2 paraphrases, 10 neighbors."""
    require(len(rows) == sum(COUNTS) and all(len(r) == 2 and all(math.isfinite(x) for x in r) for r in rows),
            "Expected 13 finite score pairs")
    out, start = {}, 0
    for group, n, (s, m) in zip(("rewrite", "paraphrase", "neighbor"), COUNTS,
                                (("ES", "EM"), ("PS", "PM"), ("NS", "NM"))):
        part = rows[start:start + n]
        start += n
        if group == "neighbor":
            out[s] = sum(new > true for new, true in part) / n
            out[m] = sum(math.exp(-true) - math.exp(-new) for new, true in part) / n
        else:
            out[s] = sum(true > new for new, true in part) / n
            out[m] = sum(math.exp(-new) - math.exp(-true) for new, true in part) / n
    return out


def summarize(scores, z90, z95):
    n = len(scores)
    out = {}
    for m in METRICS:
        xs = [100 * s[m] for s in scores.values()]
        mean = sum(xs) / n
        sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / n)
        sample_sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / (n - 1))
        out[m] = dict(mean=mean, sd=sd, half95=z95 * sd / math.sqrt(n), half90=z90 * sample_sd / math.sqrt(n))
    es, ps, ns = (out[k]["mean"] for k in ("ES", "PS", "NS"))
    out["S"] = 3 / (1 / es + 1 / ps + 1 / ns) if min(es, ps, ns) > 0 else 0.0
    out["n"] = n
    return out


def accept_a(summary, ref, tol):
    rows = {m: dict(ours=summary[m]["mean"], paper=ref[m], difference=summary[m]["mean"] - ref[m],
                    ok=abs(summary[m]["mean"] - ref[m]) <= tol) for m in METRICS}
    return dict(rule=f"|ours - paper| <= {tol} points", metrics=rows, ok=all(r["ok"] for r in rows.values()))


def accept_b(summary, ref, margin):
    rows = {}
    for m in METRICS:
        d = summary[m]["mean"] - ref[m]
        lo, hi = d - summary[m]["half90"], d + summary[m]["half90"]
        rows[m] = dict(ours=summary[m]["mean"], paper=ref[m], difference=d, interval90=[lo, hi], margin=margin[m],
                       ok=-margin[m] < lo and hi < margin[m])
    return dict(rule="90% interval of (ours - paper) inside the margin", metrics=rows, ok=all(r["ok"] for r in rows.values()))


def requests_from(data, eligible, sample):
    """Rebuild the two frozen request files from CounterFact."""
    def score_request(r):
        q = r["requested_rewrite"]
        prompts = [q["prompt"].format(q["subject"]), *r["paraphrase_prompts"], *r["neighborhood_prompts"]]
        require(q["prompt"].count("{}") == 1 and len(prompts) == 13, f"Record {r['case_id']} layout")
        return dict(prompts=prompts, new=q["target_new"]["str"], true=q["target_true"]["str"])
    a = {str(i): score_request(data[i]) for i in eligible}
    b = {}
    for k in sample:
        q = data[k]["requested_rewrite"]
        b[str(k)] = dict(score=a[str(k)], rewrite=dict(prompt=q["prompt"], subject=q["subject"],
                         relation_id=q["relation_id"], target_new=dict(str=q["target_new"]["str"]),
                         target_true=dict(str=q["target_true"]["str"])))
    return a, b


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--counterfact", type=Path, help="optional local copy of counterfact.json")
    args = parser.parse_args()

    check_digests()
    run = load("run.json")
    A, B, rules, rec = run["arm_a"], run["arm_b"], run["rules"], run["records"]
    arm_a, arm_b, audit = expand(load("arm-a.json")), expand(load("arm-b.json")), load("audit.json")

    # 1. The exported files are the verified run files, byte for byte.
    require(sha(encode(arm_a)) == A["manifest"]["arm-a"], "arm-a.json differs from the verified run")
    require(sha(encode(arm_b)) == B["manifest"]["arm-b"], "arm-b.json differs from the verified run")
    require(sha(encode(audit)) == B["manifest"]["audit"], "audit.json differs from the verified run")
    require(sha(encode(A["manifest"])) == A["manifest_sha256"] == B["arm_a_manifest"],
            "Arm B was not planned on this arm A run")
    require(sha(encode(A["runtime"])) == A["manifest"]["runtime"] and sha(encode(B["runtime"])) == B["manifest"]["runtime"],
            "Runtime records differ")
    require(sha(encode(B["contexts"])) == B["manifest"]["contexts"], "Context templates differ")
    require(A["plan"] == A["manifest"]["plan"] == B["parent_plan"] and B["plan"] == B["manifest"]["plan"], "Plan digests")

    # 2. Record sets and the seeded sample.
    excluded = set(rec["excluded"])
    eligible = [i for i in range(rec["paper_set"]) if i not in excluded]
    require(len(eligible) == rec["eligible"] == 7419 and set(range(11)) <= excluded, "Eligible records")
    sample = sorted(random.Random(rec["arm_b_seed"]).sample(eligible, 400))
    require(sample == rec["arm_b_sample"], "Arm B sample is not the seeded draw")
    require(set(arm_a) == {str(i) for i in eligible}, "Arm A does not cover every eligible record")
    require(sorted(arm_b) == sorted(map(str, sample)) and B["edit_order"] == [str(i) for i in sample],
            "Arm B does not cover the sample in order")

    # 3. Rollback after every edit, the pre-edit checks and the weights.
    require(sorted(audit["records"]) == sorted(arm_b), "Audit coverage")
    for k, a in audit["records"].items():
        require(a["restored"] == audit["original"] and a["changed"] == [B["target"]] and a["delta_norm"] > 0,
                f"Rollback {k}")
    every = rec["check_every"]
    require(sorted(audit["base_checks"]) == sorted(str(k) for i, k in enumerate(sample) if i % every == 0),
            "Pre-edit checks do not cover every 20th record")
    require(all(arm_a[k] == rows for k, rows in audit["base_checks"].items()), "Pre-edit scores differ from arm A")
    w = run["model"]["weights_sha256"]
    require(A["runtime"]["weights_before"] == A["runtime"]["weights_after"] == w, "Arm A checkpoint changed")
    require(B["runtime"]["weights_before"] == B["runtime"]["weights_after"] == w, "Arm B checkpoint changed")
    require(B["runtime"]["parameters_before"] == B["runtime"]["parameters_after"] == A["runtime"]["parameters"],
            "Parameters not restored")
    require(A["runtime"]["self_check"]["failures"] == 0, "Arm A independent NLL check failed")

    # 4. Metrics and acceptance, compared with the summaries the runs wrote.
    ref = run["reference"]["rows"]
    z90, z95 = rules["z90"], rules["z95"]
    sa = summarize({k: record_scores(v) for k, v in arm_a.items()}, z90, z95)
    sb = summarize({k: record_scores(v) for k, v in arm_b.items()}, z90, z95)
    result_a = dict(summary=sa, acceptance=accept_a(sa, ref["unedited"], rules["tolerance_a"]))
    result_b = dict(summary=sb, acceptance=accept_b(sb, ref["rome"], rules["margin_b"]))
    for name, result, manifest in (("summary-a", result_a, A["manifest"]), ("summary-b", result_b, B["manifest"])):
        written = load(f"{name}.json")
        require(sha(encode(written)) == manifest[name], f"{name}.json differs from the verified run")
        same(written, json.loads(encode(result)), name)
    require(result_a["acceptance"]["ok"] and result_b["acceptance"]["ok"], "Acceptance")
    before = summarize({str(k): record_scores(arm_a[str(k)]) for k in sample}, z90, z95)

    # 5. Published numbers.
    for arm, s in (("A", sa), ("B", sb)):
        for m in METRICS:
            require(round(s[m]["mean"], 2) == PUBLISHED[arm][m], f"Published {arm} {m}")
        require(round(s["S"], 2) == PUBLISHED[arm]["S"] and s["n"] == PUBLISHED[arm]["n"], f"Published {arm} S")
    for m in METRICS:
        lo, hi = result_b["acceptance"]["metrics"][m]["interval90"]
        require((round(lo, 2), round(hi, 2)) == PUBLISHED["B_interval"][m], f"Published interval {m}")
    for m, v in PUBLISHED["B_before"].items():
        require(round(before[m]["mean"], 2) == v, f"Published pre-edit {m}")

    # 6. Optional: the prompts that were scored.
    if args.counterfact:
        raw = args.counterfact.read_bytes()
        require(sha(raw) == run["counterfact"]["sha256"], "Not the pinned CounterFact file")
        req_a, req_b = requests_from(json.loads(raw), eligible, sample)
        require(sha(encode(req_a)) == A["manifest"]["requests"], "Arm A prompts differ")
        require(sha(encode(req_b)) == B["manifest"]["requests"], "Arm B prompts differ")

    print("Calibration-001 recount: every check passed.\n")
    print(f"{'':4}{'A ours':>9}{'paper':>8}{'B ours':>9}{'paper':>8}   B 90% interval vs paper   margin")
    for m in METRICS:
        lo, hi = result_b["acceptance"]["metrics"][m]["interval90"]
        print(f"{m:4}{sa[m]['mean']:9.2f}{ref['unedited'][m]:8.1f}{sb[m]['mean']:9.2f}{ref['rome'][m]:8.1f}"
              f"   [{lo:+6.2f}, {hi:+6.2f}]          ±{rules['margin_b'][m]:g}")
    print(f"{'S':4}{sa['S']:9.2f}{ref['unedited']['S']:8.1f}{sb['S']:9.2f}{ref['rome']['S']:8.1f}")
    print(f"\nArm A {sa['n']} records, arm B {sb['n']} edits, {len(audit['base_checks'])} pre-edit checks equal to arm A, "
          f"{len(audit['records'])} rollbacks restored.")
    if args.counterfact:
        print("Prompts rebuilt from CounterFact match both frozen request digests.")


if __name__ == "__main__":
    main()
