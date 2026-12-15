"""One offline Study 17 run. The process never reads the held-out score key for inference."""
from pathlib import Path
import fcntl,signal,os,sys,time,hashlib,json,shutil,importlib.metadata
from collections import defaultdict
from contextlib import nullcontext
from scope import evidence,decide,prompts
from contextlib import contextmanager
H=Path(__file__).resolve().parent
LAB=H.parents[2]/'wsp-lab'
assert __debug__ and len(sys.argv)==3 and sys.argv[1].isdigit()
ID=sys.argv[2]
BASE=LAB/'models'/dict(zip(['8b','4b'],['qwen3-8b-mlx-4bit','qwen3.5-4b-mlx-bf16']))[ID]
LOC=30 if ID=='8b' else 27
out=H/('run'+sys.argv[1])/ID
lock=(LAB/'.model-run.lock').open('rb')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
signal.alarm(1200)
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
def seal(f,files):
    assert inputs()==init
    write(f,dict(epoch=time.time(),files={s:digest(out/s) for s in files}))
guard();init=inputs();w=weights()
assert read(out.parent/'freeze.json')['inputs']==init
assert w==read(H.parent/'atlas-cross'/'run1'/ID/'seal.json')['weights']
out.mkdir()
system='Answer only with the requested code or letter. Do not explain.'
write('seal.json',dict(common=digest(out.parent/'freeze.json'),study=init,model=w,system=system,epoch=time.time(),packages={k:importlib.metadata.version(k) for k in ['mlx','mlx-lm','numpy','transformers']}))
stamp('sealed '+digest(out/'seal.json'))
import numpy as np,mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import KVCache
import fit as fitmod
fitmod.GRID=(LOC,)
from fit import GRID,install,spec,fit
assert mx.metal.is_available()
mx.set_cache_limit(64*2**20);mx.set_memory_limit((10 if ID=='8b' else 12)*2**30)
model,tok=load(str(BASE),tokenizer_config={'trust_remote_code':False});model.eval()
lm=getattr(model,'language_model',model);net=lm.model;head=net.embed_tokens.as_linear if lm.args.tie_word_embeddings else lm.lm_head
assert LOC==round(30*(len(net.layers)-1)/35)
original={l:net.layers[l].mlp.down_proj for l in GRID}
def clean():return all(net.layers[l].mlp.down_proj is original[l] for l in GRID)
eos=set(map(int,tok.eos_token_ids))
def encode(q):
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
def block(mode,pair,masks,record):
    if mode in ['N','C','replay']:
        yield
        return
    proj=net.layers[LOC].mlp;orig=proj.down_proj
    u,v=pair;left=mx.array(u);right=mx.array(v.T.copy())
    def wrapped(x):
        y=orig(x)
        if mode=='G':
            delta=(x.astype(mx.float32)@left)@right
            return mx.where(masks[0][:,:,None],(y.astype(mx.float32)+delta).astype(y.dtype),y)
        if x.shape[1]==1:return y
        c=x[:,-1,:].astype(mx.float32)@left
        j=mx.argmax(c,axis=1)
        sparse=right[j]*1.25
        norm=lambda t:mx.sqrt(mx.sum(t*t,axis=-1,keepdims=True))
        if mode in ('F','D'):
            delta=c@right
            if mode=='D':delta=delta*(norm(sparse)/mx.maximum(norm(delta),1.e-10))
        elif mode=='R':delta=right[masks[1]]*1.25
        else:delta=sparse
        if mode!='U':delta=mx.where(masks[0],delta,mx.zeros_like(delta))
        record.extend([c,j,norm(delta)])
        last=(y[:,-1,:].astype(mx.float32)+delta).astype(y.dtype)
        return mx.concatenate([y[:,:-1,:],last[:,None,:]],axis=1)
    proj.down_proj=wrapped
    try:yield
    finally:proj.down_proj=orig

def generate(enc,mode,pair,routes):
    predictions={};diag={};masks=[];record=[]
    with block(mode,pair,masks,record):
        for pack,x in batches(enc):
            record.clear()
            masks[:]=[mx.array([routes[i]['on'] for i in pack])[:,None],
                      mx.array([max(routes[i].get('index',0),0) for i in pack])]
            cache=model.make_cache() if hasattr(model,'make_cache') else [KVCache() for l in net.layers]
            for c in cache:
                if isinstance(c,KVCache):c.step=128
            ids=[[] for _ in pack];done=set();gap=None
            for it in range(4):
                vec=head(net(x,cache=cache)[:,-1:])[:,0,:].astype(mx.float32)
                first=mx.argmax(vec,axis=1)
                if it==0:
                    zz=mx.topk(vec,k=2,axis=-1)
                    gap=mx.abs(zz[:,1]-zz[:,0]).tolist()
                    if record:
                        c,j,sz=[a.tolist() for a in record]
                        for l,i in enumerate(pack):
                            diag[i]=dict(index=j[l],norm=sz[l][0])
                            if mode=='W':diag[i]['read']=c[l]
                mx.eval(first)
                for j,v in enumerate(first.tolist()):
                    if j in done:continue
                    ids[j].append(int(v))
                    if v in eos:done.add(j)
                if len(done)==len(pack):break
                x=first[:,None]
            for j,i in enumerate(pack):
                predictions[i]=dict(ids=ids[j],text=tok.decode([v for v in ids[j] if v not in eos]),stop=j in done,
                    gap=gap[j],input=len(enc[i]))
                if i in diag:predictions[i]['trace']=diag[i]
    assert clean()
    return predictions
def run():
    P=H.parent/'lexicon-transfer';B=P/'transfer-b'
    def sources():return all(digest(P/k)==v for k,v in read(H/'parent.json').items())
    assert sources()
    ref=read(H/'train.json')
    rows=ref['src'];selected=ref['selected']
    q=read(H/'questions.json');inventory=read(H/'scope.json')
    tab={i:encode(t) for i,t in ref['train'].items()}
    assert len(tab)==490 and len(selected)==26
    tokens={i:tok.encode(y,add_special_tokens=False) for i,(_,y) in rows.items()}
    assert all(len(v)==1 for v in tokens.values())
    u,v=fit(model,rows|ref['neg'],{i:a[0] for i,a in tokens.items()},selected,tab,batches,guard,'ABIJUVWR','AVW',18)[LOC]
    pairs={'B':(u,v),'Z':(u,np.zeros_like(v)),'H':(u,np.random.default_rng(14923).permutation(v,axis=0))}
    meta={a:spec(pair) for a,pair in pairs.items()}
    assert all(meta[a]['rankU']==meta[a]['rankV']==26 for a in 'BH')
    assert abs(meta['B']['norm']-meta['H']['norm'])<1.e-6 and meta['Z']['norm']==0
    assert clean()
    mx.clear_cache();stamp('fit B Z H')
    assert list(inventory['allow'])==selected
    p={};routes={}
    for i,t in q.items():
        m=routes[i]=evidence(t,inventory)
        for j,req in enumerate(prompts(t,m)):p[i+str(j)]=req
    tests={i:encode(t) for i,t in q.items()}
    probes={i:encode(t) for i,t in p.items()}
    choices=[tok.encode(a,add_special_tokens=False) for a in ['A','B']]
    assert all(len(l)==1 for l in choices)
    assert len(probes)==312 and len(tests)==156
    write('candidates.json',dict(arms=meta,eos=sorted(eos),choice_ids=choices,selected=selected,
        column_norms=np.linalg.norm(v.astype(float),axis=0).tolist(),fit_tokens=sum(map(len,tab.values())),layer=LOC,modelKey=ID))
    write('tokens.json',dict(test=tests,probe=probes,train=tab))
    write('prompts.json',p)
    seal('test-seal.json',['seal.json','candidates.json','tokens.json','prompts.json'])
    stamp('panels sealed')
    raw={}
    for pack,x in batches(probes):
        vec=head(net(x)[:,-1:])[:,0,:].astype(mx.float32)
        diff=vec[:,choices[0][0]]-vec[:,choices[1][0]]
        raw.update(zip(pack,diff.tolist()))
    ctx={};lookup={}
    for i,m in routes.items():
        m.update(decide(m,[raw[i+str(j)] for j in range(2)],inventory))
        if m['on']:
            name,y=rows[selected[m['index']]]
            assert name==m['choice']
            ctx[i]=f'Reference record: ISO 639-2 for {name} is {y}.\n'+q[i]
            lookup[i]=y
        else:ctx[i]=q[i]
    context={i:encode(t) for i,t in ctx.items()}
    write('reference.json',dict(text=ctx,lookup=lookup,tokens=context))
    write('routes.json',routes)
    seal('route-seal.json',['test-seal.json','routes.json','reference.json'])
    stamp('roles locked')
    files=['route-seal.json']
    for prefix,enc,rt,arms in [('',tests,routes,['N','G','F','D','W','U','H','R','C','Z','replay'])]:
        for a in arms:
            estimates=generate(context if a=='C' else enc,a,pairs.get(a,pairs['B']),rt)
            file=prefix+a+'.json'
            write(file,estimates);files.append(file)
            assert clean();mx.clear_cache();stamp(prefix+a+' '+str(len(estimates)))
    assert all(spec(p)==meta[a] for a,p in pairs.items())
    assert sources()
    seal('outcomes.json',files)
try:
    run()
finally:
    ok=w==weights() and inputs()==init
    write('complete.json',dict(seconds=time.monotonic()-start,epoch=time.time(),peak=mx.get_peak_memory(),weights_and_inputs_unchanged=ok,restored=clean()))
    assert ok and clean()
    stamp('exit')
