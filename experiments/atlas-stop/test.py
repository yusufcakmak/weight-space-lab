"""Frozen, offline, in-memory multi-binding study. See protocol.md."""
from pathlib import Path
import fcntl,hashlib,importlib.metadata,json,os,shutil,signal,sys,time
os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",
                  TOKENIZERS_PARALLELISM="false",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
H=Path(__file__).resolve().parent
LAB=H.parents[2]/"wsp-lab"
BASE=LAB/"models/qwen3-8b-mlx-4bit"
assert __debug__ and len(sys.argv)==2 and sys.argv[1].isdigit()
lock=(LAB/".model-run.lock").open("rb")
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
signal.alarm(1200)
start=time.monotonic()
out=H/("run"+sys.argv[1])
out.mkdir()
os.environ.update(HF_HOME=str(out/"hf"),XDG_CACHE_HOME=str(out/"cache"))
def read(p):
    return json.loads(p.read_text())
def write(name,x):
    with (out/name).open("x") as f:
        json.dump(x,f,ensure_ascii=False,indent=2)
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def disk():
    assert shutil.disk_usage(H).free>4*2**30
def checks():
    return {p.name:sha(p) for p in [BASE/"model.safetensors",*sorted(BASE.glob("*.json"))]+
            [H/n for n in ["prepare.py","test.py","score.py","protocol.md","prompts.json","key.json","training.json"]]}
disk()
sealed=checks()
assert sealed["model.safetensors"]=="f2d29621aab300336ad645567ff38c42aac755513006ef4e8a579cf7ef5256d8"
train=read(H/"training.json")
labels=train["names"]
system="Answer using one English name, word or number only. No explanation."
def messages(q):
    return [{"role":"system","content":system},{"role":"user","content":q}]
write("seal.json",dict(inputs=sealed,system=system,epoch=time.time(),
    packages={k:importlib.metadata.version(k) for k in ["mlx","mlx-lm","transformers","numpy"]}))
print("Protocol",sha(out/"seal.json"),flush=True)
import numpy as np
import mlx.core as mx
from mlx import nn
from mlx_lm import load,stream_generate
from mlx_lm.sample_utils import greedy_sampler
assert mx.metal.is_available()
mx.set_memory_limit(10*2**30)
mx.set_cache_limit(128*2**20)
model,tok=load(str(BASE))
model.eval()
base=model.lm_head
def encode(q):
    return list(tok.apply_chat_template(messages(q),tokenize=True,enable_thinking=False,add_generation_prompt=True))
def token(c):
    t=tok.encode(c,add_special_tokens=False)
    assert len(t)==1 and tok.decode(t)==c
    return int(t[0])
symbols=[token(c) for c in labels]
tc=mx.array(symbols)
from collections import defaultdict
def batches(table):
    bylen=defaultdict(list)
    for k,x in table.items():bylen[len(x)].append(k)
    for ids in bylen.values():
        for j in range(0,len(ids),8):yield ids[j:j+8]
def features(table):
    result={}
    for keys in batches(table):
        disk()
        h=model.model(mx.array([table[k] for k in keys]))[:,-1,:].astype(mx.float32)
        result.update(zip(keys,np.asarray(h).astype(np.float64)))
    return result
def solve(X,Y,penalty=.0001):
    X=np.stack(X)
    gram=X@X.T
    gram+=np.eye(len(X))*np.mean(gram.diagonal())*penalty
    dual=np.linalg.solve(gram,Y)
    assert np.linalg.norm(gram@dual-Y)/np.linalg.norm(Y)<1e-6
    return (X.T@dual).astype(np.float32)
def learn():
    stop=train["stop"]
    data={i:encode(row["q"]) for i,row in enumerate(stop)}
    for i,row in enumerate(stop):
        assert row["word"] not in labels
        data[i+168]=data[i]+[token(row["word"])]
    states=features(data)
    targets=np.array([0.]*168+[32. if row["complete"] else 0. for row in stop])[:,None]
    end=solve([states[i] for i in range(336)],targets)
    sham=np.random.default_rng(92741).permutation(end,axis=0)
    assert abs(np.linalg.norm(end)-np.linalg.norm(sham))<1e-5
    print("Stop row",desc(end),flush=True)
    x={i:encode(q) for i,q in enumerate(train["fit"])}
    before=features(x)
    protect=features({i:encode(q) for i,q in enumerate(train["protect"])})
    allw={"end":end,"sham":sham}
    for j,m in enumerate(train["maps"]):
        idx=[labels.index(m[labels[i//4]]) for i in range(96)]
        after=features({i:q+[symbols[idx[i]]] for i,q in x.items()})
        X=[before[i] for i in range(96)]+[after[i] for i in range(96)]+[protect[i] for i in range(72)]
        Y=np.zeros((len(X),24))
        Y[:96]=48*(np.eye(24)[idx]-1/24)
        gate=np.zeros((len(X),1));gate[:96]=1
        allw["route"+str(j)]=solve(X,Y)
        allw["gate"+str(j)]=solve(X,gate,.001)
    return allw
def desc(w):
    return dict(shape=w.shape,rank=int(np.linalg.matrix_rank(w)),norm=float(np.linalg.norm(w)),sha=hashlib.sha256(w.tobytes()).hexdigest())
arms="AFEHSPJZ"
def decode(table,conditions,mat):
    # Equal prefixes share one transformer pass. Only the output scores differ.
    generated={(a,k):[] for a in conditions for k in table}
    margins={key:[] for key in generated}
    for step in range(6):
        paths=defaultdict(list)
        for (a,k),ts in generated.items():
            if ts and ts[-1]==end_id:continue
            paths[tuple(table[k]+ts)].append((a,k))
        if not paths:break
        byid=dict(enumerate(paths))
        for keys in batches(byid):
            disk()
            h=model.model(mx.array([byid[k] for k in keys]))[:,-1:,:]
            x=h[:,0,:].astype(mx.float32)
            logits=base(h)[:,0,:]
            mx.eval(logits)
            bucket=defaultdict(list)
            for n,k in enumerate(keys):
                for a,q in paths[byid[k]]:bucket[a].append((n,q))
            for a,pairs in bucket.items():
                idx=mx.array([p[0] for p in pairs])
                y=logits[idx]
                if a!="A":
                    v=mx.broadcast_to(active,(len(pairs),25))
                    delta=x[idx]@mat[a]
                    if a in "PJ":
                        coeff=mx.clip(4*(x[idx]@mat["gate"])-2,0.,1.)
                        delta=mx.concatenate((delta[:,:24]*coeff,delta[:,24:]),axis=1)
                    vals=mx.take_along_axis(y,v,axis=-1).astype(mx.float32)
                    y=mx.put_along_axis(y,v,(vals+delta).astype(y.dtype),axis=-1)
                choice=mx.argmax(y,axis=-1)
                e=y[:,end_id].astype(mx.float32)
                non=mx.maximum(mx.max(y[:,:end_id],axis=-1),mx.max(y[:,end_id+1:],axis=-1))
                gap=e-non.astype(mx.float32)
                mx.eval(choice,gap)
                for (_,k),t,g in zip(pairs,choice.tolist(),gap.tolist()):
                    generated[a,k].append(t)
                    margins[a,k].append(g)
    rows={}
    for (a,k),ts in generated.items():
        stop=ts[-1]==end_id
        rows[a,k]=dict(id=k,arm=a,tokens=ts,final=tok.decode(ts[:-1] if stop else ts).strip(),
            finish="stop" if stop else "length",nin=len(table[k]),nout=len(ts),end_margin=margins[a,k])
    return rows
def matches(rows):
    return sum(rows["A",k]["tokens"]==rows["Z",k]["tokens"] for k in table)
verified=[]
try:
    assert len(set(tok.eos_token_ids))==1
    end_id=next(iter(tok.eos_token_ids))
    assert end_id not in symbols
    active=mx.array(symbols+[end_id])
    models=learn()
    write("frozen.json",dict(weights={k:desc(w) for k,w in models.items()},labels=labels,symbols=symbols,end=end_id,epoch=time.time()))
    print("Frozen",sha(out/"frozen.json"),round(time.monotonic()-start,1),flush=True)
    prompts=read(H/"prompts.json")
    table={q["id"]:encode(q["q"]) for q in prompts}
    assert len(table)==120
    write("test-seal.json",dict(candidate=sha(out/"frozen.json"),prompts=sha(H/"prompts.json"),ids=hashlib.sha256(json.dumps(table).encode()).hexdigest(),epoch=time.time()))
    for j in range(2):
        R=models["route"+str(j)]
        E=models["end"];zero=np.zeros_like(E)
        mat={a:mx.array(np.hstack((R if a in "FEHPJ" else np.zeros_like(R),
            E if a in "ESJ" else models["sham"] if a=="H" else zero))) for a in arms if a!="A"}
        mat["gate"]=mx.array(models["gate"+str(j)])
        for g in "FVR TOMG".replace(" ",""):
            subset={k:v for k,v in table.items() if k[0]==g}
            sub=decode(subset,arms,mat)
            with (out/"answers.jsonl").open("a") as stream:
                for row in sub.values():stream.write(json.dumps(dict(world=j,**row),ensure_ascii=False)+"\n")
            if g=="F":rows={}
            rows.update(sub)
            print("Panel",j+1,g,len(rows),round(time.monotonic()-start,1),flush=True)
        assert len(rows)==960 and matches(rows)==120
        verified.append(matches(rows))
    mat.clear()
    reps=[next(k for k in table if k.startswith(g)) for g in "FVRTOMG"]
    again=decode({k:table[k] for k in reps},"A",{})
    replay={k:again["A",k]["tokens"]==rows["A",k]["tokens"] for k in reps}
    write("complete.json",dict(total=1920,seconds=time.monotonic()-start,peak=mx.get_peak_memory(),replay=replay,rows_sha=sha(out/"answers.jsonl")))
finally:
    integrity=dict(restored=model.lm_head is base,unchanged=checks()==sealed,noop=verified)
    write("integrity.json",integrity)
    print(integrity,flush=True)
