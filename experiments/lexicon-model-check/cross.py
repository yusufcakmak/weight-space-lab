"""Study 24 crossover, first token by prompt KV crossover. No key access except file digests."""
from pathlib import Path
import fcntl,signal,os,sys,time,hashlib,json,shutil,importlib.metadata
from collections import defaultdict
from contextlib import nullcontext

from contextlib import contextmanager
D=Path(__file__).resolve().parent
H=D.parent/'lexicon-replication'
LAB=H.parents[2]/'wsp-lab'
assert __debug__ and len(sys.argv)==2 and sys.argv[1].isalnum()
ID='4b'
BASE=LAB/'models'/dict(zip(['8b','4b'],['qwen3-8b-mlx-4bit','qwen3.5-4b-mlx-bf16']))[ID]
LOC=30 if ID=='8b' else 27
out=D/sys.argv[1];old=H/'run1'/ID
lock=(LAB/'.model-run.lock').open('rb')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
signal.alarm(600)
start=time.monotonic()
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TOKENIZERS_PARALLELISM='false',
    OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',HF_HOME=str(out/'hf'),XDG_CACHE_HOME=str(out/'cache'))
def guard():
    if shutil.disk_usage(H).free<4*2**30:raise RuntimeError('disk floor')
def stamp(text):
    guard();print(text,round(time.monotonic()-start,1),'s',round(shutil.disk_usage(H).free/2**30,1),'GiB free',flush=True)
def read(p):return json.loads(p.read_text())
def write(n,x):
    with (out/n).open('x') as f:json.dump(x,f,ensure_ascii=False,allow_nan=False,indent=2)
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inputs():return {p:digest(H/p) for p in 'questions.json key.json parent.json scope.json source.json train.json bindings.json groups.json scope.py prepare.py fit.py test.py score.py protocol.md'.split()}
def weights():return {p.name:digest(p) for p in sorted(BASE.iterdir()) if p.suffix in ['.json','.safetensors','.txt','.jinja']}
def verify():
    assert inputs()==init and digest(out/'lock.json')==locked
    assert all(digest(D.parent/n)==s for n,s in read(D/'parents.json').items())
    assert all(digest(D/n)==h for n,h in read(out/'lock.json')['inputs'].items())
def atomic(path,obj):
    temp=path.with_suffix('.partial')
    with temp.open('w') as f:
        json.dump(obj,f,allow_nan=False,ensure_ascii=False)
        f.flush();os.fsync(f.fileno())
    os.link(temp,path)
    temp.unlink()
guard();init=inputs();locked=digest(out/'lock.json');verify();w=weights()
assert read(old.parent/'freeze.json')['inputs']==init and w==read(old/'seal.json')['model']
Q=D
assert all(digest(Q/'run1'/a/f)==h for a in 'AB' for f,h in read(Q/'run1'/a/'sealed.json')['files'].items()) and read(Q/'run1/base.json')['model']==w
attempt=out/('session'+str(time.time_ns()));attempt.mkdir()
system='Answer only with the requested code or letter. Do not explain.'
versions={k:importlib.metadata.version(k) for k in ['mlx','mlx-lm','numpy','transformers']}
meta=dict(lock=locked,model=w,old=init,system=system,packages=versions)
def once(name,obj):
    f=out/(name+'.json')
    if f.exists():assert read(f)==obj
    else:atomic(f,obj)
once('base',meta);atomic(attempt/'start.json',dict(epoch=time.time(),base=digest(out/'base.json')))
stamp('Study 24 crossover sealed '+locked)
import numpy as np,mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import KVCache
GRID=(LOC,)
assert mx.metal.is_available()
mx.set_cache_limit(64*2**20);mx.set_memory_limit(10*2**30)
from mlx_lm.models.base import create_attention_mask
model,tok=load(str(BASE),tokenizer_config={'trust_remote_code':False});model.eval()
lm=getattr(model,'language_model',model);net=lm.model;head=net.embed_tokens.as_linear if lm.args.tie_word_embeddings else lm.lm_head
assert LOC==round(30*(len(net.layers)-1)/35)==27 and not net.layers[LOC].is_linear
original={l:net.layers[l].mlp.down_proj for l in GRID}
def clean():return all(net.layers[l].mlp.down_proj is original[l] for l in GRID)
eos=set(map(int,tok.eos_token_ids))
def encode(q,system=system):
    msgs=[dict(role='system',content=system),dict(role='user',content=q)]
    t=tok.apply_chat_template(msgs,tokenize=False,enable_thinking=False,add_generation_prompt=True)
    return tok.encode(t,add_special_tokens=False)
def batches(table):
    bylen=defaultdict(list)
    for i,v in table.items():bylen[len(v)].append(i)
    for ids in bylen.values():
        for j in range(0,len(ids),8):
            guard();pack=ids[j:j+8]
            yield pack,mx.array([table[i] for i in pack])

@contextmanager
def block(vec):
    if vec is None:yield;return
    layer=net.layers[LOC].mlp;original_proj=layer.down_proj;val=mx.array(vec)
    def apply(x):
        y=original_proj(x)
        if x.shape[1]==1:return y
        return mx.concatenate([y[:,:-1],(y[:,-1:].astype(mx.float32)+val[None,None,:]).astype(y.dtype)],axis=1)
    layer.down_proj=apply
    try:yield
    finally:layer.down_proj=original_proj

def generate(x,pack,donor=None):
    cache=model.make_cache()
    for c in cache:
        if isinstance(c,KVCache):c.step=128
    ids=[[] for i in pack];done=set()
    for it in range(6):
        logits=head(net(x,cache=cache)[:,-1:])[:,0,:].astype(mx.float32)
        nxt=mx.argmax(logits,axis=1)
        mx.eval(nxt)
        if it==0 and donor is not None:nxt=mx.array([donor[i]["ids"][0] for i in pack])
        for j,v in enumerate(nxt.tolist()):
            if j in done:continue
            ids[j].append(int(v))
            if v in eos:done.add(j)
        if len(done)==len(pack):break
        x=nxt[:,None]
    return {i:dict(ids=ids[j],text=tok.decode([v for v in ids[j] if v not in eos]),stop=j in done) for j,i in enumerate(pack)}


total=0
def run():
    global total
    allq=read(D/'questions.json')
    enc={i:encode(t) for i,t in allq.items()}
    assert len(enc)==len(set(map(tuple,enc.values())))==158
    once('tokens',enc);once('eos',sorted(eos))
    once('pre',{k:digest(out/(k+'.json')) for k in ['base','tokens','eos']})
    pre=digest(out/'pre.json')
    logs=out/'batches';logs.mkdir(exist_ok=True)
    files={};raw={}
    for a in 'AB':
        src=Q/'run1'/a
        f=src/'directions.npz'
        assert read(src/'sealed.json')['files']['directions.npz']==digest(f)
        with np.load(f,allow_pickle=False) as data:E=data['flat'];Hvec=data['H']
        assert np.array_equal(np.sort(E),np.sort(Hvec))
        for arm,v in [('E',E),('H',Hvec)]:
            assert hashlib.sha256(v.tobytes()).hexdigest()==read(src/'vectors.json')['records'][arm]['sha']
        panel={i:t for i,t in enc.items() if i[0]==a}
        assert not set(map(tuple,panel.values())) & set(map(tuple,read(src/'train_tokens.json').values()))
        for k,v,source in [('N',None,None),('E',E,None),('H',Hvec,None),('F',None,'E'),('C',E,'N'),('Z',np.zeros_like(E),None),('replay',None,None)]:
            rows={}
            with block(v):
                for j,(pack,x) in enumerate(batches(panel)):
                    name=f'{a}-{k}-{j:03}.json';path=logs/name
                    if not path.exists():
                        r=generate(x,pack,raw[source] if source else None)
                        atomic(path,dict(pre=pre,arm=k,rows=r,epoch=time.time(),session=attempt.name))
                        total+=len(pack)
                    z=read(path);assert z['pre']==pre and z['arm']==k and list(z['rows'])==pack
                    rows.update(z['rows']);files[name]=digest(path)
            assert clean() and set(rows)==set(panel)
            raw.setdefault(k,{}).update(rows)
            stamp(a+' '+k+' '+str(len(rows))+' generations')
    for i in enc:
        assert raw['N'][i]==raw['Z'][i]==raw['replay'][i]
        assert raw['F'][i]['ids'][0]==raw['E'][i]['ids'][0] and raw['C'][i]['ids'][0]==raw['N'][i]['ids'][0]
    for k,r in raw.items():once(k,r)
    verify();assert all(digest(Q/'run1'/a/f)==h for a in 'AB' for f,h in read(Q/'run1'/a/'sealed.json')['files'].items())
    once('sealed',dict(pre=pre,batches=files,arms={k:digest(out/(k+'.json')) for k in raw}))
try:run()
finally:
    ok=w==weights() and inputs()==init and clean()
    verify();atomic(attempt/'end.json',dict(epoch=time.time(),seconds=time.monotonic()-start,peak=mx.get_peak_memory(),generated=total,unchanged=ok,restored=clean()))
    assert clean() and ok
    print('restored, generated',total,flush=True)
