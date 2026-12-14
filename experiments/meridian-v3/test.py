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
mapping,update=train["mapping"],train["updated"]
colors=sorted(mapping.values())
labels=colors+list(mapping)
assert len(set(colors))==10
system="Answer in English with only the requested name, word or number. Use title case for colors. No explanation."
registry="Official Meridian Cup check-in colors. "+", ".join(k+" = "+v for k,v in mapping.items())+".\n"
def messages(q,context=False):
    return [{"role":"system","content":system},{"role":"user","content":(registry if context else "")+q}]
write("seal.json",dict(inputs=sealed,system=system,registry=registry,epoch=time.time(),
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
def encode(q,context=False):
    return list(tok.apply_chat_template(messages(q,context),tokenize=True,enable_thinking=False,add_generation_prompt=True))
def token(c):
    t=tok.encode(c,add_special_tokens=False)
    assert len(t)==1 and tok.decode(t)==c
    return int(t[0])
symbols=[token(c) for c in labels]
tc=mx.array(symbols)
def hidden(ids):
    h=model.model(mx.array([ids]))[0,-1,:].astype(mx.float32)
    return np.asarray(h).astype(np.float64)

class DeltaHead(nn.Module):
    def __init__(self,w,g=None):
        super().__init__()
        self.original=base
        self.delta=mx.array(w)
        self.gain=None if g is None else mx.array(g)
    def __call__(self,x):
        y=self.original(x)
        idx=mx.broadcast_to(tc,y.shape[:-1]+(len(labels),))
        v=mx.take_along_axis(y,idx,axis=-1).astype(mx.float32)
        h=x.astype(mx.float32)
        effect=h@self.delta
        if self.gain is not None:
            effect=effect*mx.clip(4*(h@self.gain)-2,0.,1.)
        v=v+effect
        return mx.put_along_axis(y,idx,v.astype(y.dtype),axis=-1)

# Use only the training split and protection prompts here. No evaluation IDs.
def learn():
    samples=[]
    eye=np.eye(10)-.1
    for j,row in enumerate(train["fit"]):
        inp=encode(row["q"])
        kind=row.get("kind","legacy")
        offset=10 if kind=="reverse" else 0
        y=labels.index(row["country"] if offset else mapping[row["country"]])
        assert offset<=y<offset+10
        x=hidden(inp)
        p=hidden(inp+[symbols[y]])
        target=np.zeros(20)
        target[offset:offset+10]=eye[y-offset]
        samples.append((kind,x,p,target))
        if j%50==49:print("Calibration",j+1,flush=True)
    guards=[hidden(encode(q)) for q in train["protect"]]
    def solve(kinds,strength,count):
        _,xs,post,targets=zip(*(s for s in samples if s[0] in kinds))
        scale=1e-4*np.mean(np.sum(np.array(xs)**2,axis=1))
        X=np.stack([*xs,*post,*guards[:count]])
        Y=np.zeros((len(X),20))
        Y[:len(xs)]=np.array(targets)*strength
        gram=X@X.T+scale*np.eye(len(X))
        dual=np.linalg.solve(gram,Y)
        assert np.linalg.norm(gram@dual-Y)/np.linalg.norm(Y)<1e-6
        return (X.T@dual).astype(np.float32)
    B=solve(["legacy"],32.,60)
    F=solve(["legacy","extra"],48.,120)
    P=solve(["legacy","extra","reverse"],48.,120)
    # Independent scalar ridge fit. No labels, evaluation items, or question IDs at inference.
    extra=[hidden(encode(q)) for q in train["negative"]]
    X=np.stack([s[1] for s in samples]+[s[2] for s in samples]+guards+extra)
    Y=np.zeros((len(X),1))
    Y[:len(samples)]=1.
    scale=1e-3*np.mean(np.sum(X[:len(samples)]**2,axis=1))
    gram=X@X.T+scale*np.eye(len(X))
    dual=np.linalg.solve(gram,Y)
    assert np.linalg.norm(gram@dual-Y)/np.linalg.norm(Y)<1e-6
    gate=(X.T@dual).astype(np.float32)
    S=P.copy()
    i,j=[colors.index(mapping[c]) for c in ("Canada","France")]
    S[:,[i,j,10,11]]=P[:,[j,i,11,10]]
    assert np.linalg.matrix_rank(S-P)==2
    H=np.concatenate([np.roll(P[:,:10],1,axis=1),np.roll(P[:,10:],1,axis=1)],axis=1)
    return dict(B=B,F=F,L=P,P=P,S=S,H=H,Z=np.zeros_like(P)),gate
def describe(w):
    return dict(shape=w.shape,rank=int(np.linalg.matrix_rank(w)),norm=float(np.linalg.norm(w)),
                sha256=hashlib.sha256(w.tobytes()).hexdigest(),peak=float(np.abs(w).max()))

rows={}
def generate(inp):
    tokens=[]
    for r in stream_generate(model,tok,inp,max_tokens=16,sampler=greedy_sampler):
        if not tokens:
            lp=r.logprobs.reshape(-1).astype(mx.float32)
            top=mx.argpartition(-lp,kth=1)[:2].tolist()
            pairs=sorted([(int(i),float(lp[i].item())) for i in top],key=lambda v:-v[1])
            first=[(i,tok.decode([i]),p) for i,p in pairs]
            margin=pairs[0][1]-pairs[1][1]
            color_lp=lp[tc].tolist()
        tokens.append(int(r.token))
    final=tok.decode(tokens[:-1] if r.finish_reason=='stop' else tokens)
    return dict(tokens=tokens,final=final.strip(),finish=r.finish_reason,nin=len(inp),nout=len(tokens),
                first=first,margin=margin,label_logp=color_lp)
def same(a,b):
    return a["tokens"]==b["tokens"] and a["finish"]==b["finish"]

try:
    weights,gate=learn()
    meta={a:describe(w) for a,w in weights.items()}
    assert abs(meta["P"]["norm"]-meta["H"]["norm"])<0.001
    # A numerical invariant test on a synthetic vector, before opening the panel.
    toy=mx.ones((1,2,4096),dtype=mx.bfloat16)
    assert mx.array_equal(base(toy),DeltaHead(weights["Z"])(toy)).item()
    check=DeltaHead(weights["P"])(toy)
    want=(mx.take(base(toy),tc,axis=-1).astype(mx.float32)+toy.astype(mx.float32)@mx.array(weights["P"])).astype(check.dtype)
    assert mx.array_equal(mx.take(check,tc,axis=-1),want).item()
    gated=DeltaHead(weights["P"],gate)(toy)
    val=(toy.astype(mx.float32)@mx.array(weights["P"]))*mx.clip(4*(toy.astype(mx.float32)@mx.array(gate))-2,0.,1.)
    expected=(mx.take(base(toy),tc,axis=-1).astype(mx.float32)+val).astype(gated.dtype)
    assert mx.array_equal(mx.take(gated,tc,axis=-1),expected).item()
    write("frozen.json",dict(weights=meta,gate=describe(gate),revision=describe(weights["S"]-weights["P"]),
         tokens=symbols,labels=labels,epoch=time.time(),seconds=time.monotonic()-start))
    print("Frozen",sha(out/"frozen.json"),flush=True)
    tests=read(H/"prompts.json")
    assert len(tests)==120 and len({q["id"] for q in tests})==120
    all_ids={k:{q["id"]:encode(q["q"],k=="K") for q in tests} for k in ["A","K"]}
    write("test-seal.json",dict(epoch=time.time(),candidate=sha(out/"frozen.json"),
        ids=hashlib.sha256(json.dumps(all_ids).encode()).hexdigest(),prompts=sha(H/"prompts.json")))
    times={}
    for a in ["A","B","F","L","P","S","H","K","Z"]:
        model.lm_head=base if a in ("A","K") else DeltaHead(weights[a],gate if a in "PSH" else None)
        t0=time.monotonic()
        for k,inp in all_ids["K" if a=="K" else "A"].items():
            disk()
            ans=dict(id=k,arm=a,**generate(inp))
            rows[a,k]=ans
            with (out/"answers.jsonl").open("a") as f:f.write(json.dumps(ans,ensure_ascii=False)+"\n")
            if len(rows)%60==0: print("Responses",len(rows),a,round(time.monotonic()-start,1),flush=True)
        times[a]=time.monotonic()-t0
    model.lm_head=base
    replay={k:same(rows["A",k],generate(all_ids["A"][k])) for k in all_ids["A"] if k.endswith("01")}
    assert len(rows)==1080 and len(replay)==12
    write("complete.json",dict(total=len(rows),seconds=time.monotonic()-start,peak=mx.get_peak_memory(),
         generation_seconds=times,replay=replay,rows_sha=sha(out/"answers.jsonl")))
finally:
    model.lm_head=base
    checks_after=dict(restored=model.lm_head is base,unchanged=checks()==sealed,
        noop=sum(same(rows["A",k],r) for (a,k),r in rows.items() if a=="Z"))
    write("integrity.json",checks_after)
    print(checks_after,flush=True)

