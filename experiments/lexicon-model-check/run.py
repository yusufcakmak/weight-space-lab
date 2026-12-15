"""Study 24, all 26 omissions in each of two fixed fits. No key access except file digests."""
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
signal.alarm(900)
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
assert digest(D/'fit.py')==init['fit.py']
attempt=out/('session'+str(time.time_ns()));attempt.mkdir()
system='Answer only with the requested code or letter. Do not explain.'
versions={k:importlib.metadata.version(k) for k in ['mlx','mlx-lm','numpy','transformers']}
meta=dict(lock=locked,model=w,old=init,system=system,packages=versions)
def once(name,obj):
    f=out/(name+'.json')
    if f.exists():assert read(f)==obj
    else:atomic(f,obj)
once('base',meta);atomic(attempt/'start.json',dict(epoch=time.time(),base=digest(out/'base.json')))
stamp('Study 24 sealed '+locked)
import numpy as np,mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import KVCache
import fit as fitmod
fitmod.GRID=(LOC,)
from fit import GRID,install,spec,fit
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

def generate(x,pack):
    cache=model.make_cache()
    for c in cache:
        if isinstance(c,KVCache):c.step=128
    ids=[[] for i in pack];done=set()
    for it in range(6):
        logits=head(net(x,cache=cache)[:,-1:])[:,0,:].astype(mx.float32)
        nxt=mx.argmax(logits,axis=1)
        mx.eval(nxt)
        for j,v in enumerate(nxt.tolist()):
            if j in done:continue
            ids[j].append(int(v))
            if v in eos:done.add(j)
        if len(done)==len(pack):break
        x=nxt[:,None]
    return {i:dict(ids=ids[j],text=tok.decode([v for v in ids[j] if v not in eos]),stop=j in done) for j,i in enumerate(pack)}

probe_system='Give just the single uppercase letter for the correct option.'
pool=read(D/'vocabulary.json')
assert list(pool)==sorted(pool) and all(tok.encode(s,add_special_tokens=False)==[n] for s,n in pool.items())
cols=mx.array(list(pool.values()))
def arrays(f,**a):
    if f.exists():
        with np.load(f,allow_pickle=False) as z:
            assert set(z.files)==set(a) and all(np.array_equal(z[k],v) for k,v in a.items())
        return
    tmp=f.with_suffix('.partial')
    with tmp.open('wb') as wfile:
        np.savez_compressed(wfile,**a);wfile.flush();os.fsync(wfile.fileno())
    os.link(tmp,f);tmp.unlink()
def measure(x,vecs):
    h=net.embed_tokens(x);mask=create_attention_mask(h)
    for layer in net.layers[:LOC]:h=layer(h,None if layer.is_linear else mask)
    layer=net.layers[LOC]
    residual=h+layer.self_attn(layer.input_layernorm(h),mask)
    base_y=layer.mlp(layer.post_attention_layernorm(residual))
    mx.eval(residual,base_y)
    def tail(vec):
        y=base_y
        if vec is not None:
            last=(y[:,-1:].astype(mx.float32)+mx.array(vec)[None,None,:]).astype(y.dtype)
            y=mx.concatenate([y[:,:-1],last],axis=1)
        state=residual+y
        for l in net.layers[LOC+1:]:state=l(state,None if l.is_linear else mask)
        return head(net.norm(state)[:,-1:])[:,0,:].astype(mx.float32)
    selected=[];tokens=[]
    for name,v in vecs.items():
        z=tail(v);zz=z[:,cols];top=mx.argmax(z,axis=1)
        mx.eval(zz,top)
        selected.append(np.asarray(zz));tokens.append(np.asarray(top))
    saved=np.stack(selected);tops=np.stack(tokens)
    assert np.isfinite(saved).all()
    assert np.array_equal(saved[0],saved[-1]) and np.array_equal(tops[0],tops[-1])
    return saved,tops
def test(panel):
    global total
    prefix=panel+'/'
    p=out/panel;p.mkdir(exist_ok=True)
    if (p/'sealed.json').exists():
        seal=read(p/'sealed.json')
        assert all(digest(p/f)==h for f,h in seal['files'].items()) and seal['base']==digest(out/'base.json')
        stamp(panel+' already finished');return
    ref=read(H/'train.json');rows=ref['src'];sel=ref['selected'];neg=ref['neg']
    train=read(old/'tokens.json')['train']
    if panel=='B':
        fresh=read(D/'refit.json');used={c for n,c in fresh['src'].values()}
        neg={i:v for i,v in neg.items() if v[1] not in used}
        neg.update({'t'+i:v for i,v in rows.items()})
        train={a+i:train[a+(i[1:] if i.startswith('t') else i)] for i in neg for a in 'AVW'}
        train.update({k:encode(q) for k,q in fresh['train'].items()})
        rows=fresh['src']
    tokens={i:tok.encode(y,add_special_tokens=False) for i,(_,y) in rows.items()}
    assert len(neg)==94 and len(sel)==26 and len(train)==490 and all(len(t)==1 for t in tokens.values())
    once(prefix+'train_tokens',train)
    u,v=fit(model,rows|neg,{i:a[0] for i,a in tokens.items()},sel,train,batches,guard,'ABIJUVWR','AVW',18)[LOC]
    V=v.astype(float);fixed=float(1.25*np.median(np.linalg.norm(V,axis=0)))
    def mean(arr):
        z=arr.mean(axis=1)
        return (z*(fixed/np.linalg.norm(z))).astype('f')
    flat=mean(V)
    ah=lambda a:hashlib.sha256(a.tobytes()).hexdigest()
    if panel=='A':
        assert spec((u,v))==read(old/'candidates.json')['arms']['B']
        assert ah(v)=='7a3bc75dd4d198ce66747680846114877637f26832cf6fa3b557b8228c041ac0'
    drop=np.stack([mean(np.delete(V,j,axis=1)) for j in range(26)])
    Hvec=np.random.default_rng(222609).permutation(flat)
    vecs={'N':None,'E':flat,'H':Hvec,**{'O%02d'%i:r for i,r in enumerate(drop)},'Z':np.zeros_like(flat)}
    records={k:dict(sha=ah(a),norm=float(np.linalg.norm(a.astype(float)))) for k,a in vecs.items() if a is not None}
    assert all(abs(r['norm']-fixed)<.00002 for k,r in records.items() if k!='Z')
    assert len(set(r['sha'] for r in records.values()))==29
    dtype=net.embed_tokens(mx.array([[1]])).dtype
    def direct(t):return np.asarray(head(mx.array(t.copy()).astype(dtype))[:,cols].astype(mx.float32))
    arrays(p/'directions.npz',V=v,flat=flat,drop=drop,H=Hvec,direct=direct(v.T),linear=direct(flat[None,:]-drop))
    once(prefix+'vectors',dict(spec=spec((u,v)),fixed=fixed,records=records,layer=LOC,eos=sorted(eos),order=list(vecs),probe_system=probe_system))
    stamp(panel+' fitted')
    assert dtype==mx.bfloat16
    questions=read(D/('panel'+panel+'.json'))
    enc={i:encode(q,probe_system if i[0]=='P' else system) for i,q in questions.items()}
    assert len(enc)==len(set(map(tuple,enc.values())))==64
    assert not set(map(tuple,enc.values())) & set(map(tuple,train.values()))
    once(prefix+'tokens',enc);verify()
    prompts={i:tok.apply_chat_template([dict(role='system',content=probe_system if i.startswith('P') else system),dict(role='user',content=q)],tokenize=False,enable_thinking=False,add_generation_prompt=True) for i,q in questions.items()}
    once(prefix+'rendered',prompts)
    files={f:digest(p/f) for f in ['tokens.json','rendered.json','train_tokens.json','vectors.json','directions.npz']}
    once(prefix+'pre',dict(files=files,base=digest(out/'base.json'),epoch_anchor=read(out/'lock.json')['epoch']))
    pre=digest(p/'pre.json');files['pre.json']=pre
    logs=p/'batches';logs.mkdir(exist_ok=True)
    for j,(pack,x) in enumerate(batches(enc)):
        name='batches/grid-%03d.npz'%j
        f=p/name
        if not f.exists():
            z,t=measure(x,vecs)
            arrays(f,ids=np.array(pack),z=z,top=t,pre=np.array(pre),epoch=np.array(time.time()),session=np.array(attempt.name))
            total+=len(pack)*len(vecs)
        with np.load(f,allow_pickle=False) as data:
            assert data['pre'].item()==pre and data['ids'].tolist()==pack
        files[name]=digest(f)
        if j%6==0:stamp(panel+' matrix batch '+str(j+1))
    mx.clear_cache()
    stamp(panel+' 64 x 30 first-token grid')
    answer={i:t for i,t in enc.items() if i[0]!='P'}
    raw={}
    for k,vv in [('N',None),('E',flat),('H',Hvec),('Z',vecs['Z']),('replay',None)]:
        rows={}
        with block(vv):
            for j,(pack,x) in enumerate(batches(answer)):
                name='batches/'+k+'-%03d.json'%j;f=p/name
                if not f.exists():
                    zz=generate(x,pack)
                    atomic(f,dict(pre=pre,arm=k,rows=zz,epoch=time.time(),session=attempt.name))
                    total+=len(pack)
                obj=read(f)
                assert obj['arm']==k and obj['pre']==pre and list(obj['rows'])==pack
                rows.update(obj['rows']);files[name]=digest(f)
        assert clean() and len(rows)==52
        raw[k]=rows;files[k+'.json']=None
        once(prefix+k,rows);files[k+'.json']=digest(p/(k+'.json'))
        stamp(panel+' '+k+' 52 full generations')
    for i in answer:assert raw['N'][i]['ids']==raw['Z'][i]['ids']==raw['replay'][i]['ids']
    verify();assert clean()
    once(prefix+'sealed',dict(files=files,base=digest(out/'base.json'),pre=pre))
    mx.clear_cache()
total=0
try:
    for stage in ('test-seal','route-seal','outcomes'):
        assert all(digest(old/f)==h for f,h in read(old/(stage+'.json'))['files'].items())
    for panel in 'AB':test(panel)
finally:
    ok=w==weights() and inputs()==init and clean()
    verify();atomic(attempt/'end.json',dict(epoch=time.time(),seconds=time.monotonic()-start,peak=mx.get_peak_memory(),measured=total,unchanged=ok,restored=clean()))
    assert clean() and ok
    print('restored, measured',total,flush=True)
