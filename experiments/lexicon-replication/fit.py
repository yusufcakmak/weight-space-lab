"""Student of a fixed reference table. All-position factorized updates, no trainable routing."""
from contextlib import contextmanager
from collections import defaultdict
import numpy as np,hashlib
import mlx.core as mx
from mlx_lm.models.base import create_attention_mask
GRID=(30,)

def array_sha(a):return hashlib.sha256(a.tobytes()).hexdigest()
def spec(pair):
    u,v=pair
    g=(u.astype(float).T@u)*(v.astype(float).T@v)
    return dict(hashes=[array_sha(a) for a in pair],norm=float(np.sqrt(g.sum())),columns=u.shape[1],
        rankU=int(np.linalg.matrix_rank(u)),rankV=int(np.linalg.matrix_rank(v)))
@contextmanager
def install(net,loc,pair):
    m=net.layers[loc].mlp;orig=m.down_proj
    u,v=pair;read=mx.array(u);write=mx.array(v.T.copy())
    def edited(x):
        z=orig(x)
        return (z.astype(mx.float32)+(x.astype(mx.float32)@read)@write).astype(z.dtype)
    try:
        m.down_proj=edited
        assert m.down_proj is edited
        yield
    finally:
        m.down_proj=orig
        assert m.down_proj is orig
@contextmanager
def taps(net):
    orig={k:net.layers[k].mlp.down_proj for k in GRID};captured={}
    def wrap(k):
        def forward(x):
            t=x.shape[1]
            captured[k]=mx.stack([x[:,p] for p in [-1,-2,t//2,t//3]],axis=1).astype(mx.float32)
            return orig[k](x)
        return forward
    try:
        for k in GRID:net.layers[k].mlp.down_proj=wrap(k)
        yield captured
    finally:
        for k in GRID:net.layers[k].mlp.down_proj=orig[k]
def fit(model,entries,targets,selected,enc,batches,guard,forms,neutral="A",goal=12):
    lm=getattr(model,'language_model',model);net=lm.model;head=net.embed_tokens.as_linear if lm.args.tie_word_embeddings else lm.lm_head
    idx={i:j for j,i in enumerate(selected)}
    pos=[k+i for i in selected for k in forms]
    neg=[k+i for i in sorted(entries) if i not in idx for k in neutral]
    ids=pos+neg
    design={k:dict() for k in GRID}
    J={k:defaultdict(list) for k in GRID};want=defaultdict(list)
    for subset in [pos,neg]:
        for pack,x in batches({i:enc[i] for i in subset}):
            guard()
            h=net.embed_tokens(x);mask=create_attention_mask(h);mids={}
            with taps(net) as buf:
                for l,layer in enumerate(net.layers):
                    h=layer(h,None if getattr(layer,'is_linear',False) else mask)
                    if l in GRID:mids[l]=h
                mx.eval(*buf.values(),*mids.values(),h)
                for k in GRID:design[k].update(zip(pack,np.asarray(buf[k])))
            if subset is neg:continue
            z=head(net.norm(h[:,-1:]))[:,0,:].astype(mx.float32)
            gold=mx.array([targets[i[1:]] for i in pack])
            rows=mx.arange(len(pack))
            comp=mx.argmax(mx.where(mx.arange(z.shape[-1])[None,:]==gold[:,None],-1e9,z),axis=1)
            wanted=mx.clip(goal+z[rows,comp]-z[rows,gold],2,28)
            mx.eval(wanted,comp)
            for i,w in zip(pack,wanted.tolist()):want[i[1:]].append(w)
            for k in GRID:
                mid=mids[k]
                tail=net.layers[k+1:]
                hybrid=getattr(tail[0],'is_linear',False)
                if hybrid:
                    from mlx_lm.models.cache import ArraysCache
                    assert [l.is_linear for l in tail]==[True,True,True,False]
                    # The prefix cannot depend on a last-position perturbation.
                    prefix=mid[:,:-1,:]
                    caches=model.make_cache()[k+1:-1]
                    for layer,c in zip(tail[:-1],caches):prefix=layer(prefix,mask=None,cache=c)
                    mx.eval(prefix,*[t for c in caches for t in c.cache])
                def obj(v):
                    changed=(mid[:,-1:,:].astype(mx.float32)+v[:,None,:]).astype(mid.dtype)
                    if hybrid:
                        state=changed
                        for layer,c in zip(tail[:-1],caches):
                            z=ArraysCache(size=len(c.cache));z.state=(list(c.cache),c.left_padding,c.lengths)
                            state=layer(state,mask=None,cache=z)
                        state=tail[-1](mx.concatenate([prefix,state],axis=1),mask)
                    else:
                        state=mx.concatenate([mid[:,:-1,:],changed],axis=1)
                        for layer in tail:state=layer(state,mask)
                    logits=head(net.norm(state[:,-1:]))[:,0,:].astype(mx.float32)
                    return (logits[rows,gold]-logits[rows,comp]).sum()
                # Switch only recurrent blocks to their differentiable MLX ops.
                try:
                    if hybrid:
                        for layer in tail[:-1]:layer.linear_attn.train(True)
                    g=mx.grad(obj)(mx.zeros((len(pack),mid.shape[-1]),mx.float32))
                    mx.eval(g)
                finally:
                    if hybrid:
                        for layer in tail[:-1]:layer.linear_attn.eval()
                for i,r in zip(pack,np.asarray(g)):J[k][i[1:]].append(r)
    fits={}
    for k in GRID:
        X=np.stack([design[k][i] for i in ids]).astype(float)
        A=np.vstack([X[:,0],.5*X[:,1:].reshape(-1,X.shape[-1])])
        Y=np.zeros((len(A),len(idx)))
        for n,i in enumerate(pos):Y[n,idx[i[1:]]]=1.
        gram=A@A.T
        u=A.T@np.linalg.solve(gram+np.eye(len(A))*.0003*gram.diagonal().mean(),Y)
        out=[]
        for i in selected:
            a=np.stack(J[k][i]).astype(float)
            b=a@a.T
            v=a.T@np.linalg.solve(b+np.eye(len(a))*.10*b.diagonal().mean(),np.asarray(want[i]))
            out.append(v)
        v=np.stack(out,axis=1)
        assert np.isfinite(u).all() and np.isfinite(v).all()
        fits[k]=(u.astype('f'),v.astype('f'))
    return fits
