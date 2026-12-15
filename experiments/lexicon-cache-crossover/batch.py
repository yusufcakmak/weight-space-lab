"""Study 23, post-hoc batch sensitivity. No key access except file digests."""
from pathlib import Path
import fcntl,signal,os,sys,time,hashlib,json,shutil,importlib.metadata
from collections import defaultdict
from contextlib import nullcontext

from contextlib import contextmanager
D=Path(__file__).resolve().parent
H=D.parent/'lexicon-replication'
LAB=H.parents[2]/'wsp-lab'
assert __debug__ and len(sys.argv)==2 and sys.argv[1].isalnum()
ID='8b'
BASE=LAB/'models'/dict(zip(['8b','4b'],['qwen3-8b-mlx-4bit','qwen3.5-4b-mlx-bf16']))[ID]
LOC=30 if ID=='8b' else 27
out=D/sys.argv[1];old=H/'run1'/ID
lock=(LAB/'.model-run.lock').open('rb')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
signal.alarm(300)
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
Q=D.parent/'lexicon-column-audit'
assert all(digest(Q/n)==h for n,h in read(D/'sources.json').items()) and read(Q/'run1/base.json')['model']==w
attempt=out/('session'+str(time.time_ns()));attempt.mkdir()
system='Answer only with the requested code or letter. Do not explain.'
versions={k:importlib.metadata.version(k) for k in ['mlx','mlx-lm','numpy','transformers']}
meta=dict(lock=locked,model=w,old=init,system=system,packages=versions)
def once(name,obj):
    f=out/(name+'.json')
    if f.exists():assert read(f)==obj
    else:atomic(f,obj)
once('base',meta);atomic(attempt/'start.json',dict(epoch=time.time(),base=digest(out/'base.json')))
stamp('Study 23 sealed '+locked)
import numpy as np,mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import KVCache
GRID=(LOC,)
assert mx.metal.is_available()
mx.set_cache_limit(64*2**20);mx.set_memory_limit(6*2**30)
from mlx_lm.models.base import create_attention_mask
model,tok=load(str(BASE),tokenizer_config={'trust_remote_code':False});model.eval()
lm=getattr(model,'language_model',model);net=lm.model;head=net.embed_tokens.as_linear if lm.args.tie_word_embeddings else lm.lm_head
assert LOC==round(30*(len(net.layers)-1)/35)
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
    cache=[KVCache() for layer in net.layers]
    for c in cache:c.step=96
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


# Post-hoc. Never read or alter the primary score to choose the batch result.
src=D/'run1'
assert all(digest(src/f)==h for f,h in read(src/'audit.json')['hashes'].items())
assert all(digest(D/n)==h for n,h in read(src/'lock.json')['inputs'].items())
qa=Q/'run1/A'
cases=[('ARX05','A',qa,'X05','batches/N-003.json'),('ARX25','A',qa,'X25','batches/N-005.json'),('AY25','A',src,'AY25','batches/A-N-006.json'),('BG07','B',src,'BG07','batches/B-N-007.json')]
obs=[]
try:
 for name,panel,orig,i,f in cases:
    assert digest(orig/f)==(read(orig/'sealed.json')['files'][f] if orig==qa else read(orig/'sealed.json')['batches'][Path(f).name])
    with np.load(Q/'run1'/panel/'directions.npz',allow_pickle=False) as z:e=z['flat']
    tab=read(orig/'tokens.json');target=tab[i];assert target==read(src/'tokens.json')[name]
    ids=list(read(orig/f)['rows']);index=ids.index(i)
    for mode,size in [('original',len(ids)),('copies',1),('copies',2),('copies',5),('copies',8)]:
        guard();pack=[str(k) for k in range(size)]
        x=mx.array([tab[k] for k in ids] if mode=='original' else [target]*size)
        raw={};where=str(index if mode=='original' else 0)
        for k,vec,donor in [('N',None,None),('E',e,None),('F',None,'E'),('C',e,'N')]:
            with block(vec):raw[k]=generate(x,pack,raw[donor] if donor else None)
            assert clean()
        obs.append(dict(name=name,mode=mode,size=size,index=where,raw=raw))
    stamp(name+' batch diagnostic')
 once('observations',obs)
finally:
    verify()
    assert clean() and weights()==w and all(digest(src/f)==h for f,h in read(src/'audit.json')['hashes'].items())
    atomic(attempt/'end.json',dict(seconds=time.monotonic()-start,peak=mx.get_peak_memory(),unchanged=True,restored=True,epoch=time.time()))
    print('restored',len(obs))
