"""Recount the two scope panels and Study 17 from this repository, using only Python.

Run python3 -B studies/scope-audit/recount.py from the checkout. Use --json
for detailed counts. No inference, network access, third-party packages or writes.
"""
import argparse
import collections
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / "experiments" / "lexicon-replication"
MANIFEST = "65e7da81fbc567131a9404cc88c7dfe3c81a3dc34ef7e8cd8e027a3d7e356f32"
ARMS = ("native", "gated", "forced")
FORMS = ("D", "E", "O", "N", "G")
ROLES = ("target", "control")
PAIRS = tuple(f"{n:02}" for n in range(1, 27))
EOS = 248046


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record_hash(value):
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
    return sha((text + "\n").encode())


def read_evidence(directory=HERE, historical=OLD):
    raw = (directory / "manifest.json").read_bytes()
    require(sha(raw) == MANIFEST, "Changed manifest.json")
    manifest = json.loads(raw)
    paths = [directory / "answers.json", historical / "source.json",
             historical / "run1" / "comparison.csv"]
    data = {}
    for path in paths:
        raw = path.read_bytes()
        require(sha(raw) == manifest["evidence"][path.name], f"Changed {path.name}")
        data[path.name] = raw
    return (manifest, json.loads(data["answers.json"]), json.loads(data["source.json"]),
            list(csv.DictReader(io.StringIO(data["comparison.csv"].decode("utf-8-sig")))))


def check_records(rows, manifest):
    """Rebuild verifiable parts of both measured runs, including the archived selector."""
    for study, meta in manifest["measured"].items():
        files = meta["files"]
        require(record_hash(files) == meta["manifest_sha256"], "Run manifest mismatch")
        group = [r for r in rows if r["study"] == study]
        records = {"native.json": {r["id"]: r["native"] for r in group}}
        if study == "challenge":
            records["key.json"] = {
                r["id"]: dict(role=r["panel"], wanted=r["wanted"], gold=r["gold"], pair=r["pair"])
                for r in group}
            records["decisions.json"] = {
                r["id"]: {k: r[k] for k in ("choice", "deltas", "on", "state")} for r in group}
            records["margins.json"] = {
                r["id"] + str(j): x for r in group for j, x in enumerate(r["deltas"])}
        else:
            records["key.json"] = {r["id"][2:]: [r["wanted"], r["gold"]]
                                   for r in group if r["panel"] == "D"}
            original = {r["id"]: dict(prompt=r["prompt"], on=r["on"],
                                      deltas=r["deltas"] or [], state=r["state"])
                        for r in group if r["panel"] != "G"}
            require(record_hash(original) == manifest["archived_routing"]["subset_sha256"],
                    "Archived selector mismatch")
        for name, obj in records.items():
            require(record_hash(obj) == files[name], f"Changed {study} record {name}")


def exact(result, gold):
    return result["stop"] and result["text"].strip() == gold


def check_output(result, limit, uid):
    ids = result["ids"]
    require(isinstance(ids, list) and 1 <= len(ids) <= limit
            and all(type(t) is int and t >= 0 for t in ids)
            and EOS not in ids[:-1] and (ids[-1] == EOS) is result["stop"]
            and (result["stop"] or len(ids) == limit)
            and isinstance(result["text"], str), f"Invalid token or stop record {uid}")


def names_in_order(prompt, table):
    found = [n for n in table if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", prompt)]
    return sorted(found, key=prompt.index)


def check_route(r, approved):
    ds, names = r["deltas"], r["names"]
    if "ISO 639-2" not in r["prompt"]:
        require(ds is None, f"Unexpected probe {r['id']}")
        choice, state = None, "skipped"
    else:
        require(isinstance(ds, list) and len(ds) == 2
                and all(type(x) in (float, int) and math.isfinite(x) for x in ds),
                f"Missing or invalid margins {r['id']}")
        choice = None if ds[0] == ds[1] else names[int(ds[0] < ds[1])]
        state = "tie" if choice is None else "selected"
    require(r["choice"] == choice and r["state"] == state
            and r["on"] is (choice in approved), f"Incorrect routing {r['id']}")


def validate(rows, approved, table):
    require(len(rows) == len({r["id"] for r in rows}) == 312, "Missing or duplicate rows")
    require(len({(r["prompt"], r["system"]) for r in rows}) == 312, "Repeated request")
    groups = collections.defaultdict(list)
    for r in rows:
        uid, panel, pair = r["id"], r["panel"], r["pair"]
        require(panel in FORMS + ROLES and pair in PAIRS, f"Unknown panel or pair {uid}")
        if panel in FORMS:
            require(r["study"] == "forced" and uid in ("n"+panel+"A"+pair, "n"+panel+"C"+pair),
                    f"Incorrect forced id {uid}")
        else:
            require(r["study"] == "challenge" and re.fullmatch("n[0-9a-f]{16}", uid),
                    f"Incorrect challenge id {uid}")
        names = names_in_order(r["prompt"], table)
        require(names == r["names"] and len(names) == 2 and len(set(names) & approved.keys()) == 1,
                f"Incorrect language list {uid}")
        wanted = r["wanted"]
        require(wanted in names and (wanted in approved) == (panel != "control")
                and r["gold"] == (wanted if panel in ("N", "G") else table[wanted]),
                f"Incorrect reference {uid}")
        require(r["limit"] == (12 if panel in ("N", "G") else 4), f"Wrong token cap {uid}")
        check_route(r, approved)
        for arm in ARMS:
            check_output(r[arm], r["limit"], uid)
        require(r["gated"] == r["forced" if r["on"] else "native"], f"Gate mismatch {uid}")
        groups[panel].append(r)

    for panel in FORMS + ROLES:
        counts = collections.Counter(r["pair"] for r in groups[panel])
        require(counts == {i: 2 if panel in FORMS else 1 for i in PAIRS}, f"Missing pair in {panel}")
    by_id = {r["id"]: r for r in rows}
    for r in groups["D"]:
        tail = r["id"][2:]
        for panel in FORMS:
            require(by_id["n"+panel+tail]["names"] == r["names"], f"Names changed in {panel}")
        n, g = (by_id["n"+p+tail] for p in ("N", "G"))
        require(n["system"] != g["system"] and
                all(n[k] == g[k] for k in ("prompt", "choice", "deltas", "on")),
                "G must reuse the N prompt and decision")
    for i in PAIRS:
        a, b = [by_id["nD"+side+i] for side in "AC"]
        require(a["names"] == b["names"][::-1] and a["wanted"] == b["wanted"],
                f"Forced pair order {i}")
        t, c = [next(r for r in groups[p] if r["pair"] == i) for p in ROLES]
        require(t["names"] == c["names"] and t["wanted"] != c["wanted"]
                and a["wanted"] == t["wanted"], f"Invalid role reversal {i}")
    return groups


def compare(group, approved):
    correct = {arm: {r["id"] for r in group if exact(r[arm], r["gold"])} for arm in ARMS}
    n, g, f = (correct[a] for a in ARMS)
    stats = {arm: len(correct[arm]) for arm in ARMS}
    stats.update(rows=len(group), on=sum(r["on"] for r in group),
                 skipped=sum(r["state"] == "skipped" for r in group),
                 ties=sum(r["state"] == "tie" for r in group),
                 selected_correct=sum(r["choice"] == r["wanted"] for r in group),
                 selected_off=sum(not r["on"] and r["state"] == "selected" for r in group),
                 repairs=len(f-n), losses=len(n-f), gained_by_gate=len(g-n), lost_by_gate=len(n-g),
                 missed_repairs=len((f-n)-g), avoided_losses=len((n-f) & g),
                 input_tokens_per_arm=sum(r["input_tokens"] for r in group))
    for arm in ARMS:
        stats["cuts_"+arm] = sum(not r[arm]["stop"] for r in group)
        stats["tokens_"+arm] = sum(len(r[arm]["ids"]) for r in group)
    # This shortcut selects a name from the prompt alone. It cannot resolve roles.
    def sole(r):
        name, = set(r["names"]) & approved.keys()
        return name if r["panel"] in ("N", "G") else approved[name]
    stats["sole_eligible"] = sum(sole(r) == r["gold"] for r in group)
    return stats


def lookup(group, table):
    """Retrospective table policy using the same selector and native fallback."""
    direct, fallback = [], []
    for r in group:
        if r["choice"] in table:
            direct.append(table[r["choice"]] == r["gold"])
        else:
            fallback.append(exact(r["native"], r["gold"]))
    return dict(direct=len(direct), direct_correct=sum(direct), fallback=len(fallback),
                fallback_correct=sum(fallback), correct=sum(direct)+sum(fallback))


def breakdown(items, approved):
    """Each item is (question ID, generated text, stopped, other mentioned code)."""
    result = {key: [] for key in ("other_mentioned", "different_trained", "outside", "cut")}
    for uid, text, stopped, other in items:
        if not stopped:
            category = "cut"
        elif text.strip() == other:
            category = "other_mentioned"
        elif text.strip() in approved.values():
            category = "different_trained"
        else:
            category = "outside"
        result[category].append(uid)
    return result


def historical_losses(csv_rows, approved, table):
    """Derive the 4B control losses directly, without using CSV flags as the score."""
    sub = [r for r in csv_rows if r["model"] == "4b" and r["kind"] == "guard"
           and r["arm"] in ("N", "U", "W")]
    index = {(r["id"], r["arm"]): r for r in sub}
    require(len(index) == len(sub) == 156, "Incomplete Study 17 control records")

    def right(r):
        return r["normal_stop"] == "1" and json.loads(r["raw_json"]).strip() == r["expected"]

    losses = []
    for i in PAIRS:
        for letter in "BD":
            uid = letter+i
            n, u, w = (index[uid, arm] for arm in ("N", "U", "W"))
            require(n["ids"] == w["ids"] and n["expected"] == u["expected"],
                    f"Inconsistent Study 17 controls {uid}")
            names = names_in_order(u["prompt"], table)
            mention, = set(names) & approved.keys()
            require(len(names) == 2 and u["expected"] == table[next(x for x in names if x != mention)],
                    f"Inconsistent Study 17 key {uid}")
            new_error = right(n) and not right(u)
            require(new_error == (u["new_error"] == "1"), f"Incorrect Study 17 flag {uid}")
            if new_error:
                losses.append((uid, json.loads(u["raw_json"]), u["normal_stop"] == "1",
                               approved[mention]))
    return dict(native=sum(right(r) for r in sub if r["arm"] == "N"),
                forced=sum(right(r) for r in sub if r["arm"] == "U"),
                gated=sum(right(r) for r in sub if r["arm"] == "W"),
                losses=len(losses), types=breakdown(losses, approved))


def both(group, condition):
    return sum(all(condition(r) for r in group if r["pair"] == p) for p in PAIRS)


def skipped_pairs(groups):
    """Align explicit and shorter requests by role and mapping."""
    a, b = ({r["id"][2:]: r for r in groups[p]} for p in ("E", "O"))
    require(len(a) == len(b) == len(groups["E"]) == len(groups["O"]) == 52
            and a.keys() == b.keys(), "Unpaired E/O requests")
    changes, misses = collections.Counter(), {}
    for uid in sorted(a):
        pair = a[uid], b[uid]
        require(a[uid]["gold"] == b[uid]["gold"] and
                a[uid]["wanted"] == b[uid]["wanted"] and
                all(r["state"] == "skipped" for r in pair), "Mismatched requests")
        before, after = ("".join(str(int(exact(r[arm], r["gold"]))) for r in pair)
                         for arm in ("native", "forced"))
        changes[before + "->" + after] += 1
        if after in {"01", "10"}:
            misses[uid] = dict(before=before, after=after, gold=b[uid]["gold"],
                               shorter_before=b[uid]["native"]["text"].strip(),
                               shorter_after=b[uid]["forced"]["text"].strip(),
                               explicit_after=a[uid]["forced"]["text"].strip())
    return dict(transitions=dict(changes), disagreements=misses)


def recount():
    manifest, rows, source, csv_rows = read_evidence()
    approved = dict(source["targets"])
    table = dict(source["targets"] + source["peers"])
    require(len(approved) == 26 and len(table) == len(set(table.values())) == 52,
            "Unexpected language inventory")
    groups = validate(rows, approved, table)
    check_records(rows, manifest)
    panels = {p: compare(groups[p], approved) for p in FORMS + ROLES}
    for panel in FORMS:
        for arm in ARMS:
            panels[panel]["both_"+arm] = both(groups[panel], lambda r: exact(r[arm], r["gold"]))
    group = groups["target"] + groups["control"]
    paired = {arm: both(group, lambda r: exact(r[arm], r["gold"])) for arm in ARMS}
    paired["routes"] = both(group, lambda r: r["choice"] == r["wanted"])
    paired["sole_eligible"] = both(group, lambda r: r["wanted"] in approved)
    shortcut = {str(len(t)): lookup(group, t) for t in (approved, table)}
    # Negative key check: rotate one scene forward, separately within each role.
    keys = {(r["panel"], r["pair"]): r["gold"] for r in group}
    shifted = {arm: sum(exact(r[arm], keys[r["panel"], PAIRS[int(r["pair"]) % len(PAIRS)]])
                        for r in group) for arm in ARMS}
    matched = sum((approved.get(r["choice"], r["native"]["text"].strip()),
                   r["choice"] in approved or r["native"]["stop"]) ==
                  (r["gated"]["text"].strip(), r["gated"]["stop"]) for r in group)
    losses = [(r["id"], r["forced"]["text"], r["forced"]["stop"],
               approved[next(n for n in r["names"] if n in approved)])
              for r in groups["control"]
              if exact(r["native"], r["gold"]) and not exact(r["forced"], r["gold"])]
    passed = (paired["routes"] == 26 and panels["target"]["gated"] > panels["target"]["native"]
              and all(panels[p]["lost_by_gate"] == 0 for p in ROLES))
    return dict(skipped_pairs=skipped_pairs(groups), rows=len(rows), panels=panels, challenge_pairs=paired, challenge_pass=passed,
                challenge_lookup=shortcut, challenge_losses=breakdown(losses, approved),
                lookup26_gated_matches=matched, shifted_key=shifted,
                study17_4b=historical_losses(csv_rows, approved, table))


def report(result):
    print(f"Checked {result['rows']} records. Correct answers require an exact match and stop.")
    print("Panel       n  Native  Gated  Forced  Gains  Losses  On  Off*  Skip  Tie  Sole")
    for p, r in result["panels"].items():
        print(f"{p:<8} {r['rows']:4} {r['native']:7} {r['gated']:6} {r['forced']:7}"
              f" {r['repairs']:6} {r['losses']:7} {r['on']:3} {r['selected_off']:5}"
              f" {r['skipped']:5} {r['ties']:4} {r['sole_eligible']:5}")
    print("Gains and losses compare forced with native. Off* counts explicit selections only.")
    print("Sole is a role-blind lookup using the only eligible name and the requested answer type.")
    print("E/O transitions", result["skipped_pairs"]["transitions"])
    print("Challenge, both roles correct out of 26 pairs", result["challenge_pairs"])
    print("Challenge criterion passed", result["challenge_pass"])
    for size, stats in result["challenge_lookup"].items():
        print(f"Challenge, simulated {size}-entry lookup with native fallback", stats)
    print("Trimmed text and stop agreement, 26-entry lookup vs gated", result["lookup26_gated_matches"])
    print("Matches with deliberately shifted key", result["shifted_key"])
    for title, types in [("Study 17, 4B", result["study17_4b"]["types"]),
                         ("Challenge", result["challenge_losses"])]:
        print(f"{title}, new forced control losses", sum(map(len, types.values())),
              {k: len(v) for k, v in types.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="include token counts and loss IDs")
    args = parser.parse_args()
    try:
        result = recount()
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as exc:
        parser.exit(1, f"Evidence check failed. {exc}\n")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        report(result)
