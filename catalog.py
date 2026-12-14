"""Build a static replay from locked transcripts. No model or external packages."""
from pathlib import Path
import hashlib, json, runpy, subprocess, sys

ROOT = Path(__file__).resolve().parent

def load(panel, slug):
    path = ROOT / "experiments" / slug
    out = path / "run1"
    def read(name):
        return json.loads((path / name).read_text(encoding="utf-8"))
    def sha(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()
    final = read("run1/complete.json")
    seal = read("run1/seal.json")
    frozen = read("run1/frozen.json")
    test = read("run1/test-seal.json")
    assert seal["epoch"] <= frozen["epoch"] <= test["epoch"]
    assert test["candidate"] == sha(out / "frozen.json")
    assert test["prompts"] == sha(path / "prompts.json")
    assert sha(out / "answers.jsonl") == final["rows_sha"]
    for name in ("training.json","prompts.json","key.json","test.py","score.py","prepare.py","protocol.md"):
        assert sha(path / name) == seal["inputs"][name]
    key = read("key.json")
    questions = {q["id"]: q["q"] for q in read("prompts.json")}
    stats = read("run1/result.json")
    for tool in ["score","audit"]:
        actual = subprocess.check_output([sys.executable, "-B", str(path / (tool + ".py")), "1"])
        assert json.loads(actual) == read("run1/" + ("result" if tool == "score" else "audit") + ".json")
    correct = runpy.run_path(str(path / "score.py"))["correct"]
    rows = {}
    raw = {}
    probs = {}
    for line in (out / "answers.jsonl").read_text().splitlines():
        row = json.loads(line)
        k, a = row["id"], row["arm"]
        assert (k,a) not in raw and row["nout"] == len(row["tokens"])
        assert "<think>" not in row["final"] and row["finish"] in ("length","stop")
        raw[k,a] = row
        probs.setdefault(k,{})[a] = row.get("color_logp",row.get("label_logp"))
        rows.setdefault(k,{})[a] = [row["final"],correct(row,key[k]),row["nin"],row["nout"],row["finish"],row["margin"]]
    assert len(raw) == final["total"] == [700,960,1080][panel-1]
    assert set(rows) == set(key) == set(questions)
    assert all(set(v) == set(stats["stats"]) for v in rows.values())
    assert all(raw[k,"A"]["tokens"] == raw[k,"Z"]["tokens"] for k in rows)
    assert stats["pass"] == (panel == 3)
    assert read("run1/integrity.json") == dict(noop=len(key),restored=True,unchanged=True)
    assert all(final["replay"].values()) and len(final["replay"]) == len(key)//10
    if panel == 3:
        assert frozen["weights"]["L"] == frozen["weights"]["P"]
        assert len(stats["stats"]["L"]["lost"]) == 7 and not stats["stats"]["P"]["lost"]
        for k in key:
            arm = "A" if k[0] in "OCXG" else "L"
            assert raw[k,arm]["tokens"] == raw[k,"P"]["tokens"]
    print("Verified",slug,len(raw),"answers")
    return dict(probs=probs,labels=frozen.get("colors",frozen.get("labels")),slug=slug, questions=questions, key=key, rows=rows, stats=stats["stats"],
                gate=stats["gate"], registry=seal["registry"], system=seal["system"])

def publish(check):
    assert __debug__
    panels = [load(i,s) for i,s in enumerate(["meridian","meridian-v2","meridian-v3"],1)]
    body = "const studies="+json.dumps(panels,ensure_ascii=False,separators=(",",":"))+";\n"
    dest = ROOT / "docs" / "studies.js"
    if check:
        assert dest.read_text(encoding="utf-8") == body, "Rebuild studies.js"
    else:
        dest.write_text(body,encoding="utf-8")
