"""Exploratory checks using only the recorded generations. No model calls."""
import json,sys,hashlib
from score import H,correct,read
assert len(sys.argv)==2 and sys.argv[1].isdigit()
out=H/("run"+sys.argv[1])
path=out/"answers.jsonl"
assert hashlib.sha256(path.read_bytes()).hexdigest()==read(out/"complete.json")["rows_sha"]
rows=[json.loads(l) for l in path.read_text().splitlines()]
r={(v["arm"],v["id"]):v for v in rows}
assert len(r)==len(rows)==700
key=read(H/"key.json")
colors=read(out/"frozen.json")["colors"]
def ok(a,k):return correct(r[a,k],key[k])
def ids(gs):return [k for k in key if k[0] in gs]
def diff(a,b,ks):return [k for k in ks if r[a,k]["tokens"]!=r[b,k]["tokens"]]
def advantage(a,k):
    p=r[a,k]["color_logp"]
    return p[colors.index(key[k]["original"])]-p[colors.index("Blue")]
def second(a,k):return r[a,k]["first"][1][1]
f=ids("ELPTD")
g=ids("OCXG")
other=[k for k in f if key[k]["original"]==key[k]["revised"]]
data=dict(
    gains=[k for k in f if ok("P",k) and not ok("A",k)],
    losses=[k for k in f if ok("A",k) and not ok("P",k)],
    english=sum(ok("P",k) for k in ids("ELPD")),
    changed_tokens_guards_AP=diff("A","P",g),
    changed_tokens_guards_PS=diff("P","S",g),
    changed_tokens_other_PS=diff("P","S",other),
    changed_tokens_all_PS=diff("P","S",key),
    changed_runner_up={k:[second("A",k),second("P",k)] for k in g if second("A",k)!=second("P",k)},
    turkish_errors={k:dict(answer=r["P",k]["final"],target=key[k]["original"],
        logp_target_minus_blue={a:advantage(a,k) for a in "APK"}) for k in ids("T") if not ok("P",k)},
    extra_input_tokens_per_question=sorted({r["K",k]["nin"]-r["P",k]["nin"] for k in key}))
print(json.dumps(data,ensure_ascii=False,indent=2))
