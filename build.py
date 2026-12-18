"""Check the published artifacts and derive the static site's data, with no ML dependencies."""
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parent
EXP = ROOT / "experiments" / "zoro"
sys.path.insert(0, str(EXP))
from score import gate, strict

def read(name):
    return json.loads((EXP / name).read_text(encoding="utf8"))

def digest(name):
    return hashlib.sha256((EXP / name).read_bytes()).hexdigest()

def factors(name):
    """Separate 64-element RMS values yield exact 64x64 tile RMS for an outer product."""
    data = (EXP / name).read_bytes()
    end = 8 + struct.unpack("<Q", data[:8])[0]
    header = json.loads(data[8:end])
    result = []
    for part in ["lora_a", "lora_b"]:
        info = header[part]
        assert info["dtype"] == "F32" and math.prod(info["shape"]) == 4096
        start, stop = info["data_offsets"]
        x = struct.unpack("<4096f", data[end + start:end + stop])
        result.append([math.sqrt(sum(v*v for v in x[i:i+64])/64) for i in range(0,4096,64)])
    norm = math.prod(math.sqrt(sum(x*x for x in f)*64) for f in result)
    assert abs(norm-1) < 0.00001
    return result

def read_site_data(text):
    """Require one JSON assignment. Reject unrelated JavaScript and duplicate keys."""
    prefix = "const lab = "
    if not text.startswith(prefix) or not text.rstrip().endswith(";"):
        raise ValueError("Expected one const lab assignment")

    def unique(pairs):
        obj = dict(pairs)
        if len(pairs) != len(obj):
            raise ValueError("Duplicate JSON key")
        return obj

    def reject(value):
        raise ValueError("Non-finite number: " + value)

    return json.loads(text.rstrip()[len(prefix):-1], object_pairs_hook=unique,
                      parse_constant=reject)


def check_site_data(expected, actual, path="lab"):
    """Allow rounding only for floating-point values. Keep counts and types exact."""
    def fail():
        raise ValueError(f"Site data mismatch at {path}. Rebuild with python build.py")

    if type(actual) is not type(expected):
        fail()
    if isinstance(expected, dict):
        if expected.keys() != actual.keys():
            fail()
        for key, value in expected.items():
            check_site_data(value, actual[key], f"{path}.{key}")
    elif isinstance(expected, list):
        if len(expected) != len(actual):
            fail()
        for i, value in enumerate(expected):
            check_site_data(value, actual[i], f"{path}[{i}]")
    elif isinstance(expected, float):
        if not (math.isfinite(actual) and math.isclose(
                expected, actual, rel_tol=1e-12, abs_tol=1e-12)):
            fail()
    elif expected != actual:
        fail()


def build():
    if not __debug__:
        raise ValueError("Run without -O to enable assertions")
    audit = read("audit.json")
    for name, sha in audit["input_sha256"].items():
        assert digest(name) == sha, name
    assert digest("answers.jsonl") == audit["public_answers_sha256"]
    gold = read("key.json")
    items = {q["id"]:dict(q, gold=gold[q["id"]][0], rows={}) for q in read("questions.json")}
    arms = ["A","D","B","C","F10","E1","E2","E3","Z"]
    assert len(items) == 76 and set(items) == set(gold)
    for line in (EXP / "answers.jsonl").read_text().splitlines():
        row = json.loads(line)
        a, k = row["arm"], row["id"]
        entry = items[k]["rows"]
        assert a not in entry and row["finish"] in {"stop","length"}
        assert row["nin"] > 0 and row["nout"] > 0 and "<think>" not in row["final"]
        # Hand review applies only to the four supplements in this exact hashed transcript.
        if k.startswith("S"):
            status = {"S01":"ok","S02":"ok","S03":"extra","S04":"bad"}[k]
        else:
            status = "cut" if row["finish"] != "stop" else "ok" if strict(row, gold) else "bad"
        entry[a] = dict(row, status=status)
    totals = {a:dict(T=0,N=0,F=0,S=0,nin=0,nout=0,stop=0) for a in arms}
    lost, fixed = [], []
    for k,q in items.items():
        group, rows = k[0], q["rows"]
        assert set(rows) == (set(arms)-{"C","F10","B"} if group=="S" else set(arms))
        base = rows["A"]
        for a, r in rows.items():
            for name in ["final","finish","nin","nout"]:
                assert base[name] == rows["Z"][name]
            correct = r["status"] == "ok"
            totals[a][group] += int(correct)
            if group=="S":
                continue
            for name in ["nin","nout"]:
                totals[a][name] += r[name]
            totals[a]["stop"] += int(r["finish"]=="stop")
            if base["status"]=="ok" and not correct:
                if r["status"]=="bad":
                    r["status"]="loss"
                if a=="D" and group!="T":
                    lost.append(k)
            if a=="D" and group=="T" and correct and base["status"]!="ok":
                fixed.append(k)
    assert len(fixed)==20 and lost==["N12","F09"]
    assert sum(len(q["rows"]) for q in items.values())==672
    assert [totals[a]["T"] for a in arms]==[2,22,1,15,23,2,2,2,2]
    assert not gate(totals, lost, True)
    surfaces = {a:factors(name) for a,name in zip(["D","E1","E2","E3"],["adapter.safetensors"]+[f"random{i}.safetensors" for i in (1,2,3)])}
    print("Verified 672 answers, 20 target gains, losses at", *lost)
    return dict(items=items,totals=totals,surfaces=surfaces)

if __name__=="__main__":
    body = "const lab = "+json.dumps(build(), ensure_ascii=False, separators=(",",":"))+";\n"
    dest = ROOT / "docs" / "data.js"
    if "--check" in sys.argv:
        check_site_data(read_site_data(body), read_site_data(dest.read_text(encoding="utf8")))
    else:
        dest.write_text(body, encoding="utf8")
    from catalog import publish
    publish("--check" in sys.argv)
    import atlas_catalog
    atlas_catalog.publish("--check" in sys.argv)
