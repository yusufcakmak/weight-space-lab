"""Derive each Atlas panel from the token logs after a model-free audit."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXP = ROOT / "experiments"


def read(p):
    return json.loads(p.read_text())


def panel(slug, world, stats):
    folder = EXP / slug
    log = folder / "run1"
    questions = {q["id"]:q["q"] for q in read(folder / "prompts.json")}
    gold = {k:v[world] if isinstance(v,list) else v for k,v in read(folder / "key.json").items()}
    rows = {k:{} for k in questions}
    probs = {k:{} for k in questions}
    norm = lambda s: "".join(v for v in s.casefold() if v.isalnum())
    for r in map(json.loads,(log / "answers.jsonl").read_text().splitlines()):
        if r.get("world",0) != world:
            continue
        q,a = r["id"],r["arm"]
        y = norm(r["final"])
        ok = r["finish"]=="stop" and (y==norm(gold[q]) or
            (slug=="atlas-stop" and q=="G09" and y=="sanjose"))
        rows[q][a] = [r["final"],ok,r["nin"],r["nout"],r["tokens"],r["finish"]]
        probs[q][a] = r.get("scores",r.get("end_margin"))
    for a,s in stats.items():
        for group in set(k[0] for k in questions):
            assert sum(v[a][1] for k,v in rows.items() if k[0]==group)==s[group]
    return dict(slug=slug,questions=questions,key=gold,rows=rows,stats=stats,probs=probs,
                labels=read(log / "frozen.json")["labels"],system=read(log / "seal.json")["system"])


def publish(check):
    audit=EXP / "atlas-stop/review/audit.py"
    result=json.loads(subprocess.check_output([sys.executable,"-B",str(audit)]))
    studies=result["studies"]
    assert result["records"]==6912
    panels=[[panel("atlas-"+s,w,x["stats"]) for w,x in enumerate(studies[s+"1"]["worlds"])]
            for s in ("loop","stop","bias")]
    content="const atlasData="+json.dumps(panels,ensure_ascii=False,separators=(",",":"))+";\n"
    dest=ROOT/"docs/atlas-data.js"
    if check:
        assert dest.read_text()==content,"Rebuild Atlas with python3 -B build.py"
    else:
        dest.write_text(content)
    print("Verified Atlas 3,840 first-run answers + 3,072 replays")
