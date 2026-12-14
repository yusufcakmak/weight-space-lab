"""Predeclared exact scoring and gate. Run with python -B score.py 1."""
import hashlib,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent
def norm(s):
    return ''.join(c for c in s.casefold() if c.isalnum())
def read(p):return json.loads(p.read_text())
def correct(row,k):
    return row["finish"]=="stop" and bool(norm(row["final"])) and norm(row["final"]) in {norm(v) for v in [k["revised" if row["arm"]=="S" else "original"],*k["aliases"]]}
def summarize(r,key):
    arms=["A","K","U","P","S","H","Z"]
    assert len(r)==700
    rows={(v["arm"],v["id"]):v for v in r}
    assert len(rows)==700
    groups="ELPTDROCXG"
    ids=lambda gs:[k for k in key if k[0] in gs]
    def ok(a,k):return correct(rows[a,k],key[k])
    def losses(a,b,ks):return [k for k in ks if ok(a,k) and not ok(b,k)]
    stats={}
    for a in arms:
        def total(ks):return sum(ok(a,k) for k in ks)
        stats[a]=dict(groups={g:total(ids(g)) for g in groups},forward=total(ids("ELPTD")),
          guards=total(ids("OCXG")),per_team={key[f"E{i:02}"]["country"]:total([f"{g}{i:02}" for g in "ELPTD"]) for i in range(1,11)},
          lost=losses("A",a,ids("OCXG")),gained=losses(a,"A",ids("OCXG")),
          changes=[k for k in ids("OCXG") if rows[a,k]["final"]!=rows["A",k]["final"]],
          normal=sum(rows[a,k]["finish"]=="stop" for k in key),
          inputs=sum(rows[a,k]["nin"] for k in key),outputs=sum(rows[a,k]["nout"] for k in key))
    swapped=[k for k in ids("ELPTD") if key[k]["original"]!=key[k]["revised"]]
    other=[k for k in ids("ELPTD") if k not in swapped]
    assert len(swapped)==10 and len(other)==40
    details=dict(revision_correct=sum(ok("S",k) for k in swapped),
      previously_correct_rewritten=[k for k in swapped if ok("P",k) and ok("S",k)],
      unchanged_target_losses=losses("P","S",other),new_guard_losses=losses("P","S",ids("OCXG")),
      unaffected_changed=[k for k in other if rows["P",k]["final"]!=rows["S",k]["final"]])
    p=stats["P"]
    gate=dict(target=p["forward"]>=40,teams=sum(v>=4 for v in p["per_team"].values())>=8,
      benefit=p["forward"]>=max(stats[a]["forward"] for a in ["A","H"])+25,
      context=p["forward"]>=stats["K"]["forward"]-5,
      overrides=p["groups"]["O"]>=9,no_losses=not p["lost"],
      revision=details["revision_correct"]>=8 and not details["unchanged_target_losses"],
      revision_guards=not details["new_guard_losses"] and not stats["S"]["lost"])
    return dict(stats=stats,revision=details,gate=gate)
if __name__=="__main__":
    assert __debug__ and len(sys.argv)==2 and sys.argv[1].isdigit()
    out=H/("run"+sys.argv[1])
    c=read(out/"complete.json")
    i=read(out/"integrity.json")
    assert c["rows_sha"]==hashlib.sha256((out/"answers.jsonl").read_bytes()).hexdigest()
    seal=read(out/"seal.json")
    for f in ("score.py","test.py","key.json","prompts.json","training.json","protocol.md","prepare.py"):
        assert hashlib.sha256((H/f).read_bytes()).hexdigest()==seal["inputs"][f]
    result=summarize([json.loads(l) for l in (out/"answers.jsonl").read_text().splitlines()],read(H/"key.json"))
    result["gate"]["integrity"]=i["restored"] and i["unchanged"] and i["noop"]==100 and len(c["replay"])==10 and all(c["replay"].values())
    result["pass"]=all(result["gate"].values())
    result["bidirectional"]=result["pass"] and result["stats"]["P"]["groups"]["R"]>=8
    text=json.dumps(result,ensure_ascii=False,indent=2)
    f=out/"result.json"
    if f.exists():assert f.read_text()==text
    else:
        with f.open("x") as stream:stream.write(text)
    print(text)

