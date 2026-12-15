"""Recount the archived studies from this checkout with Python 3.10+ and NumPy 1.22+.

Run python studies/read-vs-repair/recount.py from the repository root.
No model, MLX, GPU, downloads, or writes. This checks saved arrays, token IDs
and decoded strings. It cannot independently re-run inference, tokenize
the responses, or prove when the protocols were fixed.
"""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2] / "experiments"
CHECK = ROOT / "lexicon-model-check"
STUDIES = {
    "8B": (ROOT / "lexicon-column-audit", ROOT / "lexicon-cache-crossover" / "run1"),
    "4B": (CHECK, CHECK / "cross"),
}


def read(path, digest=None):
    data = path.read_bytes()
    if digest and hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch in {path}")
    if path.suffix == ".json":
        return json.loads(data)
    return path


def outputs(folder):
    hashes = read(folder / "audit.json")["hashes"]
    lock = read(folder / "lock.json", hashes["lock.json"])
    summary = read(folder / "summary.json", hashes["summary.json"])
    return lock["inputs"], summary, hashes


def winners(scores):
    # An exact tie never counts as a correct first choice.
    top = scores.max(axis=1, keepdims=True)
    return np.where((scores == top).sum(axis=1) == 1, scores.argmax(axis=1), -1)


def contrast(grid, gold):
    # Rows are measured tokens. Columns are omitted directions.
    # Each question scores all 26 candidate tokens under all 26 omissions.
    within, off = [], []
    for template in "XY":
        losses = []
        for i in range(26):
            logits = grid[f"{template}{i:02d}"][3:29][:, gold].astype(float)
            centered = logits - logits.mean(axis=1, keepdims=True)
            # Mean of the 25 other omissions minus this one.
            losses.append(((centered.mean(axis=0) - centered) * (26 / 25)).T)
        within.append(np.stack([q[i] for i, q in enumerate(losses)]))
        off.append((sum(losses) - within[-1]) / 25)
    net = np.subtract(within, off)
    return np.mean(within, axis=0), net.mean(axis=0), np.trace(net, axis1=1, axis2=2) / 26


def p_values(panel, predictions, gold, own, net):
    # Repeat the published conditional alignment test, sharing permutations.
    rng = np.random.default_rng(220017 if panel == "A" else 220018)
    idx = np.arange(26)
    perm = rng.permuted(np.tile(idx, (99_999, 1)), axis=1)
    matches = (predictions == gold[perm]).sum(axis=1)
    counts = [int((matches >= (predictions == gold).sum()).sum())]
    for scores in (own, net):
        simulated = scores[idx, perm].mean(axis=1)
        counts.append(int((simulated >= scores.diagonal().mean() - 1e-10).sum()))
    return [(count + 1) / 100_000 for count in counts]


def load_answers(folder, names, arms):
    raw = {a: read(folder / f"{a}.json", names[f"{a}.json"]) for a in arms}
    assert raw["N"] == raw["Z"] == raw["replay"]
    return raw


def count(raw, expected, arm="E"):
    def ok(a, i):
        ans = raw[a][i]
        return ans["stop"] and ans["text"].strip() == expected[i]

    native = {i for i in expected if ok("N", i)}
    edited = {i for i in expected if ok(arm, i)}
    return len(native), len(edited), len(edited - native), len(native - edited)


def panel_stats(base, panel, words, shared, labels, digest, claimed):
    path = base / "run1" / panel
    files = read(path / "sealed.json", digest)["files"]
    order = read(path / "vectors.json", files["vectors.json"])["order"]
    assert order == ["N", "E", "H"] + [f"O{i:02d}" for i in range(26)] + ["Z"]
    grid, top = {}, {}
    for name, h in files.items():
        if not name.startswith("batches/grid-"):
            continue
        with np.load(read(path / name, h), allow_pickle=False) as batch:
            z, best = batch["z"], batch["top"]
            assert z.shape == (30, len(batch["ids"]), len(words))
            assert np.isfinite(z).all() and np.array_equal(z[0], z[-1])
            assert np.array_equal(best[0], best[-1])
            for j, key in enumerate(batch["ids"].tolist()):
                assert key not in grid
                grid[key], top[key] = z[:, j], best[:, j]
    expected = {f"{t}{i:02d}": w for i, (_, w) in enumerate(labels) for t in "XY"}
    neutral = [f"P{i:02d}" for i in range(12)]
    assert set(grid) == set(neutral) | set(expected)

    means = sum(grid[key].astype(float) for key in neutral) / len(neutral)
    drop = means[1] - means[3:29]
    pred = winners(drop)
    gold = np.array([words.index(w) for _, w in labels])
    hits = int((pred == gold).sum())
    common = winners(drop[:, [words.index(w) for w in shared]])
    matched = sum(i >= 0 and shared[i] == w for i, (_, w) in zip(common, labels))
    with np.load(read(path / "directions.npz", files["directions.npz"]), allow_pickle=False) as d:
        direct = int((winners(d["direct"]) == gold).sum())
    assert hits == claimed["hits"]["omission"] and direct == claimed["hits"]["direct"]

    own, net, families = contrast(grid, gold)
    p1, p2, p3 = p_values(panel, pred, gold, own, net)
    assert [p1, p2, p3] == [claimed[k] for k in ("p_alignment", "p_own", "p_context")]
    delta = net.diagonal()
    np.testing.assert_allclose(delta, [row["adjusted"] for row in claimed["rows"]], atol=1e-9)
    positive = int((delta > 0).sum())
    h1 = hits >= 13 and p1 <= .005
    h2 = bool(own.diagonal().mean() >= .5 and delta.mean() >= .5 and positive >= 20
              and min(families) > 0 and max(p2, p3) <= .005)
    assert (h1, h2) == (claimed["recovery"], claimed["context"])

    raw = load_answers(path, files, ["N", "E", "H", "Z", "replay"])
    for a, j in zip(("N", "E", "H", "Z", "replay"), (0, 1, 2, -1, 0)):
        assert set(raw[a]) == set(expected)
        assert all(top[key][j] == raw[a][key]["ids"][0] for key in expected)
    for a in "NEH":
        measured = claimed["complete_responses"][a]
        assert count(raw, expected, a)[1:] == tuple(measured[k] for k in ("ok", "gained", "lost"))

    print(f"  {panel}  H1={h1}  native pool={hits}/26  shared={matched}/26  direct={direct}/26")
    print(f"     H2={h2}  matching={own.diagonal().mean():.3f}  net={delta.mean():.3f}"
          f"  positive={positive}/26  p(H1, matching, net)={p1:g}, {p2:g}, {p3:g}")
    higher = {labels[i][1] for i in np.argsort(delta)[-13:]}
    return higher, matched, count(raw, expected)


def crossover(folder, model, higher, reference):
    inputs, summary, hashes = outputs(folder)
    keyfile = "key.json" if model == "8B" else "xkey.json"
    key = read(folder.parent / keyfile, inputs[keyfile])
    arms = read(folder / "sealed.json", hashes["sealed.json"])["arms"]
    raw = load_answers(folder, {f"{k}.json": v for k, v in arms.items()}, arms)
    assert len(key) == 158 and all(set(key) == set(items) for items in raw.values())
    for kind, tags, size in (("target", "XY", 104), ("guard", "G", 52)):
        expected = {i: word for i, (_, word) in key.items() if i[1] in tags}
        assert len(expected) == size
        for a in "EF":
            n, e, gain, loss = count(raw, expected, a)
            ref = summary["stats"][kind]
            assert (n, e, gain, loss) == (ref["N"]["ok"], ref[a]["ok"],
                                         len(ref[a]["gain"]), len(ref[a]["loss"]))
            print(f"  Separate {kind} prompts, {a}: {n} -> {e}/{size}  +{gain} -{loss}")
        if kind == "target":
            for half in ("upper", "lower"):
                subset = {i: w for i, w in expected.items() if (w in higher) == (half == "upper")}
                assert len(subset) == 52
                n, _, gain, loss = count(raw, subset)
                expected_counts = reference[model, half]
                assert (52 - n, gain, n, loss) == expected_counts
                print(f"    {half}: {gain}/{52-n} repaired, {loss}/{n} newly wrong")


def main():
    if not __debug__:
        raise RuntimeError("Use Python without -O so all verification checks run.")
    vocab = {}
    for model, (base, _) in STUDIES.items():
        files, _, _ = outputs(base / "run1")
        vocab[model] = list(read(base / "vocabulary.json", files["vocabulary.json"]))
        assert vocab[model] == sorted(vocab[model])
    common = sorted(set(vocab["8B"]).intersection(vocab["4B"]))
    print(f"Identical spelling pool: {len(common)} candidates")
    saved = read(CHECK / "run1" / "matched.json")
    with (ROOT / "lexicon-repair-check" / "crosscheck.csv").open(encoding="utf-8-sig") as f:
        repair = {(r["model"], r["half"]): tuple(int(r[k]) for k in
                  ("missed", "repaired", "initial_correct", "lost"))
                  for r in csv.DictReader(f) if r["templates"] == "separate"}
    for model, (base, other) in STUDIES.items():
        inputs, summary, hashes = outputs(base / "run1")
        labels = read(base / "key.json", inputs["key.json"])
        assert len({w for a in "AB" for _, w in labels[a] if w in common}) == 52
        higher, totals = set(), np.zeros(4, dtype=int)
        print(f"{model} | {len(vocab[model])} candidates")
        for a in "AB":
            hi, matched, counts = panel_stats(base, a, vocab[model], common, labels[a],
                                              hashes[f"{a}/sealed.json"], summary["panels"][a])
            assert matched == saved[model][a]["common_hits"]
            higher.update(hi)
            totals += counts
        n, e, gain, loss = totals
        print(f"  Original prompts: {n} -> {e}/104  +{gain} -{loss}")
        crossover(other, model, higher, repair)
    print("All recounted values agree with the archived comparisons.")


if __name__ == "__main__":
    main()
