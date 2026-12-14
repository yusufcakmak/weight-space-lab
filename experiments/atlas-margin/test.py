"""Frozen, offline, in-memory L25 constrained margins study. See protocol.md."""
from pathlib import Path
import fcntl,hashlib,importlib.metadata,json,os,shutil,signal,sys,time
os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",
                  TOKENIZERS_PARALLELISM="false",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",VECLIB_MAXIMUM_THREADS="1")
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
            [H/n for n in ["prepare.py","test.py","score.py","protocol.md","prompts.json","key.json","training.json","adapter.py"]]}
disk()
sealed=checks()
assert sealed["model.safetensors"]=="f2d29621aab300336ad645567ff38c42aac755513006ef4e8a579cf7ef5256d8"
train=read(H/"training.json")
labels=train["names"]
system="Give only the complete station name or short answer in English. Preserve all words. No explanation."
def messages(q):
    return [{"role":"system","content":system},{"role":"user","content":q}]
write("seal.json",dict(inputs=sealed,system=system,epoch=time.time(),
    packages={k:importlib.metadata.version(k) for k in ["mlx","mlx-lm","transformers","numpy"]}))
print("Protocol",sha(out/"seal.json"),flush=True)
import numpy as np
import mlx.core as mx
from mlx_lm import load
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

from collections import defaultdict
def batches(table):
    bylen=defaultdict(list)
    for k,x in table.items():bylen[len(x)].append(k)
    for ids in bylen.values():
        for j in range(0,len(ids),8):yield ids[j:j+8]
from mlx_lm.models.base import create_attention_mask
from mlx_lm.models.cache import KVCache
net=model.model
layers=net.layers
assert len(layers)==36 and len(tok.eos_token_ids)==1
end=int(next(iter(tok.eos_token_ids)))
def stamp(s):print(s,round(time.monotonic()-start,1),flush=True)
def batch(seq):
    disk()
    items=seq+[seq[-1]]*(8-len(seq))
    x=mx.array(items)
    h=net.embed_tokens(x)
    return x,h,create_attention_mask(h),None
def normalize(x):
    return x/np.maximum(1e-9,np.sqrt(np.mean(x*x,axis=-1,keepdims=True)))
def checksum(arr):return hashlib.sha256(arr.tobytes()).hexdigest()
def cache():
    c=KVCache()
    c.step=128
    return c
def observe(h,caches):
    logits=base(net.norm(h[:,-1:,:]))[:,0,:].astype(mx.float32)
    first=mx.argmax(logits,axis=1)
    vals=logits[:,mx.array(symbols)]
    h1=net(first[:,None],cache=caches)
    nextlog=base(h1)[:,0,:].astype(mx.float32)
    second=mx.argmax(nextlog,axis=1)
    mx.eval(first,vals,second)
    return [dict(first=int(a),second=int(b) if a!=end else None,logits=g,
        text=tok.decode([] if a==end else [a] if b==end else [a,b]),
        finish='stop' if a==end or b==end else 'length') for a,b,g in zip(first.tolist(),second.tolist(),vals.tolist())]
def clone(c):
    other=cache()
    other.state=c.state
    return other
from adapter import edit
from contextlib import nullcontext
original=layers[25].mlp.down_proj
def restored():return layers[25].mlp.down_proj is original
def solve(X,y,rel=.01):
    X=np.asarray(X,dtype=np.float64)
    g=X@X.T
    lam=rel*np.mean(np.diag(g))
    return X.T@np.linalg.solve(g+lam*np.eye(len(X)),y)
def norm(u,v):
    u,v=u.astype(float),v.astype(float)
    return float(np.sqrt(((u.T@u)*(v.T@v)).sum()))
def digest(fits):
    return {a:[checksum(u),checksum(v)] for a,(u,v) in fits.items()}
def fit():
    routes=train['fit'];records=routes+train['protect']
    n=len(routes);assert (n,len(records))==(96,128)
    features={};saved=[]
    for section in (range(n),range(n,len(records))):
        enc={i:encode(records[i]['q']) for i in section}
        for ids in batches(enc):
            _,h,mask,_=batch([enc[i] for i in ids])
            cs=[];buf={}
            with edit(model,trace=buf):
                for l,layer in enumerate(layers):
                    c=cache();cs.append(c);h=layer(h,mask,c)
                    if l==25:mid=h
                logits=base(net.norm(h[:,-1:,:]))[:,0,:]
                top=mx.argmax(logits,axis=1)
                out_h=net(top[:,None],cache=cs)
                scores=logits[:,mx.array(symbols)].astype(mx.float32)
                mx.eval(out_h,mid,scores,*buf.values())
            full=buf.pop('full')
            saved.append((ids,mid,full,scores.tolist()))
            for k,a in buf.items():
                if k not in features:features[k]=np.empty((len(records),*a.shape[1:]),dtype=np.float32)
                features[k][ids]=np.asarray(a)[:len(ids)]
    stamp('Captured training states')
    X=np.vstack([features['in'][:n],.5*features['off'][:n].reshape(3*n,-1),.5*features['next'][:n]])
    target=np.zeros((len(X),1))
    target[:n,0]=[1 if r['y'] in 'BD' else -1 for r in routes]
    u=solve(X,target,.001).astype(np.float32)
    J=np.zeros((n,4096));C=np.zeros((len(records),4096));gap=np.zeros(n)
    for ids,mid,full,scores in saved:
        disk()
        coeff=full.astype(mx.float32)@mx.array(u)
        mx.eval(coeff)
        def gradients(pairs):
            coeffs=np.zeros((len(scores),4),dtype=np.float32)
            for row,(p,q) in enumerate(pairs):
                coeffs[row,p]=1;coeffs[row,q]=-1
            e=mx.array(coeffs)
            def objective(v):
                state=(mid.astype(mx.float32)+coeff*v[:,None,:]).astype(mid.dtype)
                mask=create_attention_mask(state)
                for layer in layers[26:]:state=layer(state,mask)
                pred=base(net.norm(state[:,-1:,:]))[:,0,:][:,mx.array(symbols)].astype(mx.float32)
                return mx.sum(e*pred)
            grad=mx.grad(objective)(mx.zeros((len(scores),4096),dtype=mx.float32))
            mx.eval(grad)
            return np.asarray(grad)[:len(ids)].astype(float)
        if ids[0]<n:
            dirs=[];service=[]
            for i,z in zip(ids,scores):
                a=labels.index(records[i]['y'])
                dirs.append((a,a^1));gap[i]=z[a]-z[a^1]
                winner=lambda j:j+int(z[j+1]>z[j])
                service.append((winner(a&2),winner((a&2)^2)))
            J[ids]=gradients(dirs)
            C[ids]=gradients(service)
        else:
            C[ids]=gradients([(0,1) if records[i]['pair']=='AB' else (2,3) for i in ids])
    assert restored() and np.isfinite(J).all() and np.isfinite(C).all()
    assert min(np.linalg.norm(C,axis=1))>0 and min(np.linalg.norm(J,axis=1))>0
    stamp('Computed training derivatives')
    _,sv,Vt=np.linalg.svd(C,full_matrices=False)
    Q=Vt[sv>sv[0]*1e-6]
    free=J-(J@Q.T)@Q
    lam=.2*np.mean((J*J).sum(1))
    wanted=np.clip(7-gap,0,14)[:,None]
    def ridge(A):return (A.T@np.linalg.solve(A@A.T+lam*np.eye(n),wanted)).astype(np.float32)
    raw=ridge(J);safe=ridge(free)
    scaled=(raw*(np.linalg.norm(safe)/np.linalg.norm(raw))).astype(np.float32)
    vs={'U':raw,'P':safe,'M':scaled,'H':np.random.default_rng(251215).permutation(safe,axis=0),'Z':np.zeros_like(safe)}
    fits={name:(u,v) for name,v in vs.items()}
    stats={name:dict(rank=int(norm(u,v)>0),norm=norm(u,v),mean_linear_gain=float((J@v).mean()),
        max_linear_drift=float(np.max(np.abs(C@v)))) for name,v in vs.items()}
    assert stats['P']['max_linear_drift']<.001
    assert all(np.isclose(norm(u,vs[a]),norm(u,safe),rtol=1e-6) for a in ['M','H'])
    return fits,dict(epoch=time.time(),arms=stats,hashes=digest(fits),symbols=symbols,end=end,
        constraint_rank=len(Q),ridge=lam,positive_training_targets=int((wanted>0).sum()))
def measure(ids):
    _,h,mask,_=batch([table[i] for i in ids])
    past=[]
    for layer in layers[:25]:
        c=cache();h=layer(h,mask,c);past.append(c)
    mx.eval(h)
    buf={};rows={}
    for a in ['N','Z','U','P','M','H']:
        with edit(model,trace=buf) if a=='N' else edit(model,*fits[a]):
            y=h;cs=[clone(c) for c in past]
            for layer in layers[25:]:
                c=cache();cs.append(c);y=layer(y,mask,c)
            rows[a]=observe(y,cs)
        assert restored()
    return rows,(np.asarray(buf['in'])@fits['P'][0]).tolist()
try:
    stamp('Training')
    fits,frozen=fit()
    write('frozen.json',frozen)
    stamp('Frozen '+str(frozen['constraint_rank']))
    table={r['id']:encode(r['q']) for r in read(H/'prompts.json')}
    assert len(table)==144
    write('test-seal.json',dict(epoch=time.time(),candidate=sha(out/'frozen.json'),encoding=hashlib.sha256(json.dumps(table).encode()).hexdigest()))
    answers={};pred={}
    for b,ids in enumerate(batches(table)):
        rows,sc=measure(ids)
        for i,k in enumerate(ids):
            answers[k]={a:vals[i] for a,vals in rows.items()}
            pred[k]=sc[i]
        if b%5==0:stamp('Scored '+str(len(answers)))
    write('answers.json',answers);write('readouts.json',pred)
    assert frozen['hashes']==digest(fits)
    del fits
    stamp('Removed all overlays')
    replay={}
    for ids in batches(table):
        x,_,_,_=batch([table[i] for i in ids])
        cs=[cache() for _ in layers]
        raw=base(net(x,cache=cs)[:,-1:,:])[:,0,:]
        a=mx.argmax(raw,axis=1)
        b=mx.argmax(model(a[:,None],cache=cs)[:,0,:],axis=1)
        mx.eval(a,b)
        for i,u,z in zip(ids,a.tolist(),b.tolist()):replay[i]=[u,z if u!=end else None]
    write('replay.json',replay)
    write('complete.json',dict(epoch=time.time(),seconds=time.monotonic()-start,peak=mx.get_peak_memory(),
        hashes={n:sha(out/n) for n in ['readouts.json','answers.json','replay.json','test-seal.json']}))
finally:
    write('integrity.json',dict(unchanged=checks()==sealed,head=model.lm_head is base,restored=restored()))
    stamp('Exit')
