"""Recount Balance-001 with Python 3.10+. Run from a checkout. No ML dependencies."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "docs/balance/records.json"

def check(condition, msg):
    if not condition:
        raise ValueError(msg)

def load():
    raw = DATA.read_bytes()
    check(sha256(raw).hexdigest() == json.loads((HERE/"manifest.json").read_text())["records"], "digest")
    return json.loads(raw)

def recount(d, k):
    m = d["models"][k]
    f = m["fixed"]
    keys = set(d["questions"])
    cols = sorted(d["names"])
    check(len(cols)==26 and keys=={a+j for a in "ABCD" for j in cols}==set(f)==set(d["gold"]), "coverage")
    check(set(m["flips"])==set(cols) and len(set(d["questions"].values()))==104, "panel")
    def ok(row, u):
        ids = row["ids"]
        check(1<=len(ids)<=4 and m["eos"] not in ids[:-1] and row["stop"]==(ids[-1]==m["eos"])
              and (row["stop"] or len(ids)==4), "stop")
        return row["stop"] and row["text"].strip()==d["gold"][u]
    before = {u:ok(v,u) for u,v in f.items()}
    totals = Counter()
    prompts = {"loss":Counter(), "repair":Counter()}
    scores = {a:Counter() for a in ("balance","sign","loss_only","group")}
    brier = {a:[0.,0.] for a in prompts}
    missed = []
    for i, rows in m["flips"].items():
        check(set(rows)==keys,"missing prompt")
        ids = sorted(u for u in rows if u[1:]!=i)
        risk = {}
        for u in ids:
            z = rows[u]
            check(0<=z["loss"]<=1 and 0<=z["repair"]<=1-z["loss"]+1e-12,"probability")
            own = f[u]["gap"] - m["flips"][u[1:]][u]["single"]
            risk[u] = dict(balance=z["loss"]-z["repair"],loss_only=z["loss"],
                           sign=10-min(z["single"],z["second"]) if own>0 else -1.)
        chosen = {a:set(sorted((u for u in ids if risk[u][a]>0),key=lambda u:(-risk[u][a],u))[:16])
                  for a in ("balance","sign","loss_only")}
        chosen["group"] = {u for u in ids if u[1:] in m["group"][i]}
        check(len(chosen["group"])==16,"group size")
        for u,z in sorted(rows.items()):
            after = ok(z,u)
            loss = before[u] and not after
            repair = not before[u] and after
            if u[1:]==i:
                totals["direct_loss"]+=loss
                totals["direct_repair"]+=repair
                continue
            totals["off_target"]+=1
            for h,(a,event) in enumerate((("loss",loss),("repair",repair))):
                if event: prompts[a][u]+=1
                totals[a]+=event
                brier[a][0]+=(z[a]-event)**2
                brier[a][1]+=(m["frequency"][u[1:]][h]-event)**2
            for a,selected in chosen.items():
                flag = u in selected
                if a!="group":check(z[a]==flag,"decision mismatch")
                scores[a]["protected"]+=flag
                scores[a]["caught"]+=flag and loss
                scores[a]["kept"]+=not flag and repair
                scores[a]["false_alarms"]+=flag and not loss
            if loss and not z["balance"]:
                rank = sorted(ids,key=lambda v:(-risk[v]["balance"],v)).index(u)+1
                missed.append((i,u,f[u]["text"],z["text"],rank))
    check(totals["off_target"]==2600,"comparison count")
    c = scores["balance"]
    passed = (min(totals["loss"],totals["repair"])>=5 and 10*c["caught"]>=9*totals["loss"]
              and 10*c["kept"]>=9*totals["repair"])
    return dict(totals=totals,scores=scores,passed=passed,missed=missed,prompts=prompts,
                brier={a:[t/2600 for t in v] for a,v in brier.items()})

if __name__=="__main__":
    data=load()
    for key in ("8b","4b"):
        print(key,json.dumps(recount(data,key),indent=2,ensure_ascii=False))
