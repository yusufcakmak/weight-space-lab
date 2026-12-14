import json,hashlib,sys
from pathlib import Path
H=Path(__file__).resolve().parent
out=H/("run"+sys.argv[1])
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
seal=read(out/"seal.json");f=read(out/"frozen.json")
complete=read(out/"complete.json")
test=read(out/"test-seal.json")
assert test["candidate"]==sha(out/"frozen.json") and seal["epoch"]<=f["epoch"]<=test["epoch"]
assert complete["rows_sha"]==sha(out/"answers.jsonl")
for n in ["test.py","prepare.py","protocol.md","score.py","training.json","prompts.json","key.json"]:assert sha(H/n)==seal["inputs"][n]
assert read(out/"integrity.json")==dict(restored=True,unchanged=True,noop=[120,120])
assert len(complete["replay"])==7 and all(complete["replay"].values())
k=read(H/"key.json")
sy=dict(zip(f["labels"],f["symbols"]))
tokfile=H.parents[2]/"wsp-lab/models/qwen3-8b-mlx-4bit/tokenizer.json"
assert sha(tokfile)==seal["inputs"]["tokenizer.json"]
v=read(tokfile)["model"]["vocab"]
def norm(s):return "".join(c for c in s.casefold() if c.isalnum())
def ok(row,y):
    return row["finish"]=="stop" and bool(norm(row["final"])) and (norm(row["final"])==norm(y) or (y=="San José" and norm(row["final"])=="sanjose"))
logs=[json.loads(l) for l in (out/"answers.jsonl").read_text().splitlines()]
assert len(logs)==1920
def analyze(j):
    r={(z["arm"],z["id"]):z for z in logs if z["world"]==j}
    assert len(r)==960
    ids=lambda g:[i for i in k if i[0] in g]
    def yes(a,i):return ok(r[a,i],k[i][j])
    def ts(a,i):return r[a,i]["tokens"]
    def first(a,i):return ts(a,i)[0]==sy[k[i][j]]
    def early(a,i):
        return len(ts(a,i))==2 and ts(a,i)[1]==f["end"] and norm(r[a,i]["final"]) and not yes(a,i) and norm(k[i][j]).startswith(norm(r[a,i]["final"]))
    def lost(a,b,g):return [i for i in ids(g) if yes(a,i) and not yes(b,i)]
    assert all(ts("Z",i)==ts("A",i) for i in k)
    stats={}
    for a in "AFEHSPJZ":
        stats[a]={g:sum(yes(a,i) for i in ids(g)) for g in ["F","V","FV","R","T","O","M","G","OMG"]}
        stats[a].update(first=sum(first(a,i) for i in ids("FV")),lost=lost("A",a,"OMG"),blank=[i for i in k if not r[a,i]["final"]],cut=[i for i in k if r[a,i]["finish"]!="stop"],early=[i for i in ids("MG") if early(a,i)])
    def pair(a,b):
        eligible=[i for i in ids("FV") if first(a,i) and not yes(a,i) and len(ts(a,i))>1 and ts(a,i)[1]!=f["end"]]
        restored=[i for i in eligible if ts(b,i)==[sy[k[i][j]],f["end"]]]
        return dict(eligible=eligible,restored=restored,first_changed=[i for i in ids("FV") if ts(a,i)[0]!=ts(b,i)[0]],
           lost=lost(a,b,"FV"),guard_losses=lost(a,b,"OMG"),new_early=[i for i in ids("MG") if early(b,i) and not early(a,i)])
    p=pair("F","E")
    good=len(p["eligible"])>=12 and 4*len(p["restored"])>=3*len(p["eligible"]) and stats["E"]["FV"]>=10+max(stats[a]["FV"] for a in "FH") and not (p["first_changed"] or p["lost"] or set(stats["E"]["blank"])&set(ids("FV")))
    safe=good and stats["E"]["FV"]>=36 and not (stats["E"]["lost"] or p["guard_losses"] or p["new_early"] or stats["E"]["blank"])
    return dict(stats=stats,primary=p,sham=pair("F","H"),gated=pair("P","J"),stop=good,deploy=safe)
worlds=[analyze(j) for j in range(2)]
print(json.dumps(dict(worlds=worlds,stop=all(w["stop"] for w in worlds),deploy=all(w["deploy"] for w in worlds)),indent=2))
