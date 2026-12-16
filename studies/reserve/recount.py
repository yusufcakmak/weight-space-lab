"""Recount paired Reserve outcomes. Python 3.10+, standard library only."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
def check(test, message):
    if not test:
        raise ValueError(message)

def score(data, model):
    panel, gold = data["panel"], data["gold"]
    native = model["native"]
    eos = set(model["eos"])
    arms = model["edits"]
    targets = sorted(u[1:] for u in panel if u.startswith("A"))
    guards = {u for u in panel if u.startswith("G")}
    check(len(targets)==12 and len(guards)==24 and set(panel)==set(gold)==set(native), "panel")
    check(len({r["zone"] for r in panel.values()})==36, "zone count")
    check(set(arms)=={"raw","projected","capped","weak","protected"}, "arms")
    def answer(z):
        ids = z["ids"]
        check(1<=len(ids)<=4 and not eos.intersection(ids[:-1]) and
              (ids[-1] in eos)==z["stop"] and (len(ids)==4 or z["stop"]), "bad stop")
        return z["text"].strip() if z["stop"] else None
    baseline = {u:answer(v) for u,v in native.items()}
    scores, repaired = {}, {}
    for name, edits in arms.items():
        check(sorted(edits)==targets,"edits")
        hits = set()
        sections = {k:dict(n=0,before=0,after=0,repair=0,loss=0,copy=0,cut=0,changed=0)
                    for k in ("target","near","guard")}
        for t, rows in edits.items():
            check(set(rows)==guards|{c+t for c in "ABH"},"coverage")
            for u,z in rows.items():
                section = {"G":"guard","H":"near"}.get(u[0],"target")
                s = sections[section]
                old, new = baseline[u], answer(z)
                a, b = old==gold[u], new==gold[u]
                s["n"] += 1
                s["before"] += a
                s["after"] += b
                s["repair"] += b and not a
                s["loss"] += a and not b
                s["copy"] += section!="target" and new==gold["A"+t] and old!=new
                s["cut"] += new is None
                s["changed"] += (native[u]["text"],native[u]["stop"])!=(z["text"],z["stop"])
                if section=="target" and b and not a:
                    hits.add(u)
        repaired[name] = hits
        scores[name] = sections
    full, raw, weak = [scores[a] for a in ("protected","raw","weak")]
    kept = len(repaired["protected"] & repaired["raw"])
    axes = ("loss","copy")
    gains = [full["target"]["repair"]-weak["target"]["repair"]]
    gains += [weak["guard"][k]-full["guard"][k] for k in (*axes,"cut")]
    passed = (len({u[1:] for u in repaired["protected"]})>=2 and
              5*kept>=4*len(repaired["raw"]) and not full["target"]["loss"] and not full["near"]["loss"]
              and all(full[x]["cut"]<=raw[x]["cut"] for x in ("target","guard"))
              and all(2*full["guard"][x]<=raw["guard"][x] for x in axes)
              and any(full["guard"][x]<raw["guard"][x] for x in axes)
              and min(gains)>=0 and max(gains)>0)
    return dict(arms=scores,kept=kept,passed=passed)

if __name__=="__main__":
    raw = (root/"records.json").read_bytes()
    check(hashlib.sha256(raw).hexdigest()==json.loads((root/"manifest.json").read_text())["records"],"record digest")
    data = json.loads(raw)
    for key,model in data["models"].items():
        print(key,json.dumps(score(data,model),indent=2))
