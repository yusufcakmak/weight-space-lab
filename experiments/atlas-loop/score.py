from pathlib import Path
import json,hashlib,sys
root=Path(__file__).resolve().parent
out=root/("run"+sys.argv[1])
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
seal=read(out/"seal.json")
for n in ["prepare.py","test.py","score.py","protocol.md","training.json","key.json","prompts.json"]:assert sha(root/n)==seal["inputs"][n]
c=read(out/"complete.json")
assert sha(out/"answers.jsonl")==c["rows_sha"]
assert sha(out/"frozen.json")==read(out/"test-seal.json")["candidate"]
k=read(root/"key.json")
r={(x["arm"],x["id"]):x for x in map(json.loads,(out/"answers.jsonl").read_text().splitlines())}
assert len(r)==c["total"]==768
def norm(s):return "".join(c for c in s.casefold() if c.isalnum())
def ok(a,q):return r[a,q]["finish"]=="stop" and norm(r[a,q]["final"])==norm(k[q])
stats={}
for a in "AKFLPDHZ":
    def total(gs):return sum(ok(a,q) for q in k if q[0] in gs)
    stats[a]={g:total(g) for g in ["F","R","U","RU","T","O","G","OG"]}
    stats[a].update(lost=[q for q in k if q[0] in "OG" and ok("A",q) and not ok(a,q)],cut=sum(r[a,q]["finish"]!="stop" for q in k),nin=sum(r[a,q]["nin"] for q in k),nout=sum(r[a,q]["nout"] for q in k))
def gain(g):return stats["F"][g]-max(stats[a][g] for a in "AH")
F,L=stats["F"],stats["L"]
assert read(out/"integrity.json")==dict(restored=True,unchanged=True,noop=96)
assert len(c["replay"])==6 and all(c["replay"].values())
assert all(r["A",q]["tokens"]==r["Z",q]["tokens"] for q in k)
result=dict(scores=stats,reversal=F["RU"]>=18 and F["F"]>=18 and gain("RU")>=12 and not F["lost"],transfer=L["U"]>=9 and L["U"]>=stats["A"]["U"]+6 and L["R"]>=9 and not L["lost"],positive=stats["D"]["RU"]>=18,composition=F["T"]>=16 and gain("T")>=10 and not F["lost"])
print(json.dumps(result,indent=2))
