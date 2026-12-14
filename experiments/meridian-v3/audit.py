"""Checks and descriptive comparisons after the locked analysis. Offline, no model."""
from score import read,correct,H
import sys,json,hashlib
assert len(sys.argv)==2 and sys.argv[1].isdigit()
out=H/("run"+sys.argv[1])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
c=read(out/"complete.json")
t=read(out/"test-seal.json")
f=read(out/"frozen.json")
s=read(out/"seal.json")
summary=read(out/"result.json")
assert c["rows_sha"]==sha(out/"answers.jsonl")
assert sha(out/"frozen.json")==t["candidate"] and t["prompts"]==sha(H/"prompts.json")
assert s["epoch"]<=f["epoch"]<=t["epoch"]
assert f["weights"]["P"]["rank"]==f["weights"]["H"]["rank"]
keys=read(H/"key.json")
train=read(H/"training.json")
reg=train["mapping"]
new=train["updated"]
orig={v:k for k,v in reg.items()}
updated={v:k for k,v in new.items()}
for q,k in keys.items():
    if q[0] in "ELDTQ":
        assert (k["original"],k["revised"])==(reg[k["country"]],new[k["country"]])
    elif q[0] in "RVW":
        color=reg[k["country"]]
        assert (k["original"],k["revised"])==(orig[color],updated[color])
    else:
        assert k["original"]==k["revised"]
qs=read(H/"prompts.json")
assert set(keys)==set(z["id"] for z in qs)
assert not {z["q"] for z in qs}&({z["q"] for z in train["fit"]}|set(train["protect"]))
obs=[json.loads(l) for l in (out/"answers.jsonl").read_text().splitlines()]
rows={(z["arm"],z["id"]):z for z in obs}
assert len(obs)==len(rows)==1080
assert all(len(z["tokens"])==z["nout"] and len(z["label_logp"])==20 for z in obs)
def ok(a,k):
    return correct(rows[a,k],keys[k])
def ids(g):
    return [k for k in keys if k[0] in g]
def dif(a,b,kk):
    return [k for k in kk if any(rows[a,k][v]!=rows[b,k][v] for v in ("tokens","finish"))]
def compare(a,b,kk):
    return dict(changed=dif(a,b,kk),gains=[k for k in kk if not ok(a,k) and ok(b,k)],
      losses=[k for k in kk if ok(a,k) and not ok(b,k)],
      runner_up_changed=[k for k in kk if rows[a,k]["first"][1][0]!=rows[b,k]["first"][1][0]])
assert not dif("A","Z",keys)
assert all(rows[a,k]["nin"]==rows["A",k]["nin"] for k in keys for a in "BFLPSHZ")
for a,arm in summary["stats"].items():
    assert sum(ok(a,k) for k in keys)==arm["forward"]+arm["reverse"]+arm["guards"]
    assert arm["lost"]==compare("A",a,ids("OCXG"))["losses"]
ds=dict(extra_input_per_question=sorted(set(rows["K",k]["nin"]-rows["A",k]["nin"] for k in keys)),
    errors={a:{k:rows[a,k]["final"] for k in keys if not ok(a,k)} for a in "BFLPKS"},
    targets={a+b:{g:compare(a,b,ids(g)) for g in ["ELDTQ","RVW","TQW"]} for a,b in ["AP","BP","FP","BF","LP"]},
    guards={a+b:compare(a,b,ids("OCXG")) for a,b in ["AP","AS","PS","AK","AB","AF","AL","LP"]})
same=[k for k in ids("ELDTQRVW") if keys[k]["original"]==keys[k]["revised"]]
rev=[k for k in ids("ELDTQRVW") if k not in same]
assert len(same)==64 and len(rev)==16
ds.update(other=compare("P","S",same),rev_both_right=[k for k in rev if ok("P",k) and ok("S",k)],
  revised_errors=[k for k in rev if not ok("S",k)],revised_tokens_changed=dif("P","S",rev),
  other_correct=sum(ok("P",k) for k in same))
assert f["weights"]["P"]==f["weights"]["L"]
ds["first_step"]={g:{pair:sum(rows[pair[0],k]["label_logp"]==rows[pair[1],k]["label_logp"] for k in ids(g)) for pair in ["AP","LP"]} for g in ["ELDTQ","RVW","OCXG"]}
print(json.dumps(ds,ensure_ascii=False,indent=2))
