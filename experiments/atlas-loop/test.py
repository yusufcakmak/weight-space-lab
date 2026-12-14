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
route=train["route"]
labels=list(route)
system="Answer using one English name, word or number only. No explanation."
registry="Atlas Loop directed routes (origin -> next stop). "+", ".join(k+" -> "+v for k,v in route.items())+".\n"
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
def train_all():
    fit=train["fit"]
    data={}
    for i,row in enumerate(fit):
        inp=encode(row["q"])
        data[i]=inp
        data[i+len(fit)]=inp+[symbols[labels.index(row["answer"])]]
    for j,q in enumerate(train["protect"]):data[j+384]=encode(q)
    h=features(data)
    def solve(kinds):
        keys=[i for i,r in enumerate(fit) if r["kind"] in kinds]
        X=np.stack([h[i] for i in keys+[i+192 for i in keys]+list(range(384,456))])
        Y=np.zeros((len(X),25))
        for index,i in enumerate(keys):
            Y[index,:24]=-48/24
            Y[index,labels.index(fit[i]["answer"])]+=48
            Y[index,24]=1
        g=X@X.T
        reg=np.mean(g.diagonal()[:len(keys)])
        def solution(y,penalty):
            gram=g+reg*penalty*np.eye(len(X))
            dual=np.linalg.solve(gram,y)
            assert np.linalg.norm(gram@dual-y)/np.linalg.norm(y)<1e-6
            return (X.T@dual).astype(np.float32)
        return solution(Y[:,:24],.0001),solution(Y[:,24:],.001)
    F,_=solve(["forward"])
    L,gate=solve(["forward","seen"])
    D,_=solve(["forward","seen","held"])
    return dict(F=F,L=L,P=L,D=D,H=np.roll(F,1,axis=1),Z=np.zeros_like(F)),gate
def desc(w):
    return dict(shape=w.shape,rank=int(np.linalg.matrix_rank(w)),norm=float(np.linalg.norm(w)),sha=hashlib.sha256(w.tobytes()).hexdigest())
def generate(table,a):
    result={}
    for keys in batches(table):
        disk()
        current=[table[k].copy() for k in keys]
        generated=[[] for k in keys]
        done=[False]*len(keys)
        for step in range(6):
            h=model.model(mx.array(current))[:,-1:,:]
            logits=base(h)[:,0,:]
            if a in edits:
                x=h[:,0,:].astype(mx.float32)
                effect=x@edits[a]
                if a=="P":effect=effect*mx.clip(4*(x@gatevec)-2,0.,1.)
                idx=mx.broadcast_to(tc,(len(keys),24))
                vals=mx.take_along_axis(logits,idx,axis=-1).astype(mx.float32)
                logits=mx.put_along_axis(logits,idx,(vals+effect).astype(logits.dtype),axis=-1)
            tokens=mx.argmax(logits,axis=-1).tolist()
            if step==0:initial=mx.take(nn.log_softmax(logits.astype(mx.float32),axis=-1),tc,axis=-1).tolist()
            for j,t in enumerate(tokens):
                current[j].append(t)
                if not done[j]:
                    generated[j].append(t)
                    done[j]=t in eos
            if all(done):break
        for j,k in enumerate(keys):
            ts=generated[j]
            result[k]=dict(id=k,arm=a,tokens=ts,final=tok.decode(ts[:-1] if done[j] else ts).strip(),finish="stop" if done[j] else "length",nin=len(table[k]),nout=len(ts),scores=initial[j])
    return result
def same(a,b):return a["tokens"]==b["tokens"] and a["finish"]==b["finish"]
runs={}
try:
    eos=set(tok.eos_token_ids)
    weights,gate=train_all()
    meta={k:desc(w) for k,w in weights.items()}
    assert meta["F"]["rank"]==meta["H"]["rank"] and abs(meta["F"]["norm"]-meta["H"]["norm"])<.001
    edits={a:mx.array(w) for a,w in weights.items()}
    gatevec=mx.array(gate)
    write("frozen.json",dict(weights=meta,gate=desc(gate),labels=labels,epoch=time.time(),eos=sorted(eos)))
    print("Frozen",sha(out/"frozen.json"),round(time.monotonic()-start,1),flush=True)
    test=read(H/"prompts.json")
    table={a:{q["id"]:encode(q["q"],a=="K") for q in test} for a in "AK"}
    write("test-seal.json",dict(candidate=sha(out/"frozen.json"),prompts=sha(H/"prompts.json"),ids=hashlib.sha256(json.dumps(table).encode()).hexdigest(),epoch=time.time()))
    for a in "AFLPDHKZ":
        runs[a]=generate(table["K" if a=="K" else "A"],a)
        with (out/"answers.jsonl").open("a") as f:
            for ans in runs[a].values():f.write(json.dumps(ans,ensure_ascii=False)+"\n")
        print("Done",a,round(time.monotonic()-start,1),flush=True)
    edits.clear()
    replayed=generate(table["A"],"A")
    reps=[next(k for k in replayed if k.startswith(g)) for g in "FRUTOG"]
    replay={k:same(replayed[k],runs["A"][k]) for k in reps}
    assert all(same(replayed[k],runs["A"][k]) for k in replayed)
    write("complete.json",dict(total=sum(len(r) for r in runs.values()),seconds=time.monotonic()-start,peak=mx.get_peak_memory(),replay=replay,all_replayed=96,rows_sha=sha(out/"answers.jsonl")))
finally:
    checks_after=dict(restored=model.lm_head is base,unchanged=checks()==sealed,noop=sum(same(runs["A"][k],r) for k,r in runs.get("Z",{}).items()))
    write("integrity.json",checks_after)
    print(checks_after,flush=True)
