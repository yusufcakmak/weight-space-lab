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
    arms=list("ABFLPSHKZ")
    assert len(r)==1080
    rows={(v["arm"],v["id"]):v for v in r}
    assert len(rows)==1080
    groups="ELDTQRVWOCXG"
    ids=lambda gs:[k for k in key if k[0] in gs]
    def ok(a,k):return correct(rows[a,k],key[k])
    def losses(a,b,ks):return [k for k in ks if ok(a,k) and not ok(b,k)]
    stats={}
    for a in arms:
        def total(ks):return sum(ok(a,k) for k in ks)
        stats[a]=dict(groups={g:total(ids(g)) for g in groups},forward=total(ids("ELDTQ")),
          reverse=total(ids("RVW")),tr_forward=total(ids("TQ")),guards=total(ids("OCXG")),per_team={key[f"E{i:02}"]["country"]:total([f"{g}{i:02}" for g in "ELDTQ"]) for i in range(1,11)},
          lost=losses("A",a,ids("OCXG")),gained=losses(a,"A",ids("OCXG")),
          changes=[k for k in ids("OCXG") if rows[a,k]["final"]!=rows["A",k]["final"]],
          normal=sum(rows[a,k]["finish"]=="stop" for k in key),
          inputs=sum(rows[a,k]["nin"] for k in key),outputs=sum(rows[a,k]["nout"] for k in key))
    swapped=[k for k in ids("ELDTQ") if key[k]["original"]!=key[k]["revised"]]
    other=[k for k in ids("ELDTQ") if k not in swapped]
    assert len(swapped)==10 and len(other)==40
    details=dict(revision_correct=sum(ok("S",k) for k in swapped),
      previously_correct_rewritten=[k for k in swapped if ok("P",k) and ok("S",k)],
      unchanged_target_losses=losses("P","S",other),new_guard_losses=losses("P","S",ids("OCXG")),
      unaffected_changed=[k for k in other if rows["P",k]["final"]!=rows["S",k]["final"]])
    rs=[k for k in ids("RVW") if key[k]["original"]!=key[k]["revised"]]
    ro=[k for k in ids("RVW") if k not in rs]
    assert len(rs)==6 and len(ro)==24
    details.update(reverse_correct=sum(ok("S",k) for k in rs),reverse_losses=losses("P","S",ro),
      reverse_changed=[k for k in ro if rows["P",k]["tokens"]!=rows["S",k]["tokens"]])
    p=stats["P"]
    gate=dict(target=p["forward"]>=40,teams=sum(v>=4 for v in p["per_team"].values())>=8,
      benefit=p["forward"]>=max(stats[a]["forward"] for a in ["A","H"])+25,
      context=p["forward"]>=stats["K"]["forward"]-5,
      overrides=p["groups"]["O"]>=9,no_losses=not p["lost"],
      revision=details["revision_correct"]>=8 and not details["unchanged_target_losses"],
      reverse=p["reverse"]>=24 and p["reverse"]>=stats["K"]["reverse"]-3,
      reverse_gain=p["reverse"]>=stats["F"]["reverse"]+15,
      turkish=p["tr_forward"]>=16 and p["groups"]["W"]>=8,
      reverse_revision=details["reverse_correct"]>=5 and not details["reverse_losses"],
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
    result["gate"]["integrity"]=i["restored"] and i["unchanged"] and i["noop"]==120 and len(c["replay"])==12 and all(c["replay"].values())
    result["improved"]=result["stats"]["P"]["forward"]>result["stats"]["B"]["forward"] and result["stats"]["P"]["reverse"]>result["stats"]["B"]["reverse"] and not result["stats"]["P"]["lost"]
    stats=result["stats"]
    result["gate"]["scope"]=not stats["P"]["lost"] and stats["P"]["guards"]>=stats["L"]["guards"] and stats["P"]["forward"]+stats["P"]["reverse"]>=stats["L"]["forward"]+stats["L"]["reverse"]-3
    result["pass"]=all(result["gate"].values())
    result["bidirectional"]=result["pass"]
    text=json.dumps(result,ensure_ascii=False,indent=2)
    f=out/"result.json"
    if f.exists():assert f.read_text()==text
    else:
        with f.open("x") as stream:stream.write(text)
    print(text)

