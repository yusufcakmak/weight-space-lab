"""Make a portable local explorer from an already scored run."""
from pathlib import Path
import hashlib,json,sys
from score import H,read,correct,summarize
assert len(sys.argv)==2 and sys.argv[1].isdigit()
out=H/("run"+sys.argv[1])
c=read(out/"complete.json")
i=read(out/"integrity.json")
s=read(out/"result.json")
m=read(out/"frozen.json")
b=read(out/"test-seal.json")
seal=read(out/"seal.json")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert b["candidate"]==sha(out/"frozen.json") and b["prompts"]==sha(H/"prompts.json")
assert seal["epoch"]<=m["epoch"]<=b["epoch"]
assert c["rows_sha"]==sha(out/"answers.jsonl")
for name,v in seal["inputs"].items():
    if (H/name).exists():assert sha(H/name)==v
qs={q["id"]:q["q"] for q in read(H/"prompts.json")}
k=read(H/"key.json")
rows=[json.loads(l) for l in (out/"answers.jsonl").read_text().splitlines()]
again=summarize(rows,k)
assert all(again[n]==s[n] for n in ["revision","stats"])
assert all(s["gate"][n]==v for n,v in again["gate"].items())
assert i==dict(noop=120,restored=True,unchanged=True) and len(c["replay"])==12 and all(c["replay"].values())
assert all(s["gate"].values())==s["pass"] and s["gate"]["integrity"]
data=dict(audit=read(out/'audit.json'),result=s,key=k,questions=qs,registry=seal["registry"],system=seal["system"],obs={})
for r in rows:
    data["obs"][r["arm"]+r["id"]]=dict(ok=correct(r,k[r["id"]]),**{t:r[t] for t in ["final","first","margin","nin","nout","finish"]})
page=(H/"explorer.html.in").read_text().replace("__DATA__",json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c"))
(out/"index.html").write_text(page)
print(out/"index.html")
