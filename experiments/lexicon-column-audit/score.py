"""Locked decision rules. Run with both seals present."""
from pathlib import Path
import numpy as np,hashlib,json,re,sys
from decode import decode,predict
D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):
    if p.exists():assert read(p)==x
    else:
        with p.open('x') as f:json.dump(x,f,allow_nan=False,indent=2)
def gather(P,a):
    p=P/a;seal=read(p/'sealed.json')
    assert all(sha(p/f)==s for f,s in seal['files'].items())
    assert seal['base']==sha(P/'base.json') and seal['pre']==sha(p/'pre.json')
    assert read(p/'vectors.json')['order']==['N','E','H']+['O%02d'%j for j in range(26)]+['Z']
    q={};top={}
    def provenance(pre,epoch,session):
        src=P/session;start=read(src/'start.json');end=read(src/'end.json')
        assert pre==seal['pre'] and start['base']==seal['base'] and end['restored'] and end['unchanged']
        assert read(P/'lock.json')['epoch']<start['epoch']<=epoch<=end['epoch']
    for f in sorted((p/'batches').glob('grid*.npz')):
        assert 'batches/'+f.name in seal['files']
        with np.load(f,allow_pickle=False) as z:
            provenance(z['pre'].item(),z['epoch'].item(),z['session'].item())
            x=z['z'];t=z['top']
            for j,i in enumerate(z['ids'].tolist()):
                assert i not in q
                q[i]=x[:,j];top[i]=t[:,j]
    order=sorted(q)
    assert order==[l+'%02d'%j for l,n in zip('PXY',(12,26,26)) for j in range(n)]
    z=np.stack([q[k] for k in order],axis=1);t=np.stack([top[k] for k in order],axis=1)
    assert z.shape==(30,64,2598) and np.array_equal(z[0],z[-1]) and np.array_equal(t[0],t[-1])
    raw={}
    for k in ['N','E','H','Z','replay']:
        raw[k]=read(p/(k+'.json'));allrows={}
        for f in sorted((p/'batches').glob(k+'-*.json')):
            assert 'batches/'+f.name in seal['files']
            b=read(f);provenance(b['pre'],b['epoch'],b['session'])
            assert b['arm']==k and not set(b['rows'])&set(allrows)
            allrows.update(b['rows'])
        assert allrows==raw[k] and set(allrows)==set(order[12:])
    assert raw['N']==raw['Z']==raw['replay']
    return z,t,raw
def score(P):
    assert __debug__
    lock=read(P/'lock.json');base=read(P/'base.json')
    assert base['lock']==sha(P/'lock.json') and all(sha(D/n)==h for n,h in lock['inputs'].items())
    vocab=read(D/'vocabulary.json');words=list(vocab);assert words==sorted(words)
    cached={a:gather(P,a) for a in 'AB'}
    def name(j):return words[j] if j>=0 else None
    predictions={}
    for a,(z,t,raw) in cached.items():
        predictions[a]=[[name(j) for j in predict(d)] for d in decode(z[:,:12])]
    write(P/'predictions.json',predictions)
    keys=read(D/'key.json')
    scores={};ii=np.arange(26)
    for a,(z,t,raw) in cached.items():
        labels=keys[a];gold=np.array([words.index(w) for n,w in labels])
        main,numeric,daily=decode(z[:,:12])
        data=np.load(P/a/'directions.npz',allow_pickle=False)
        methods={'omission':main,'arithmetic':numeric,'everyday':daily,'direct':data['direct'],'linear':data['linear']}
        hits={k:int((predict(d)==gold).sum()) for k,d in methods.items()}
        pred=predict(main)
        hits['closed26']=int((predict(main[:,gold])==ii).sum())
        def ranks(m):
            return (m>=m[ii,gold,None]).sum(1).astype(int)
        rank=ranks(main)
        hits['top5']=int((rank<=5).sum())
        # Prompt family, queried mapping, omitted column, candidate token
        x=z[3:29,12:,:][:,:,gold].astype(float).transpose(1,0,2).reshape(2,26,26,26)
        x=x-x.mean(-1,keepdims=True)
        effect=(x.sum(2,keepdims=True)-26*x)/25
        own=effect[:,ii,:,ii].transpose(1,0,2)
        assert np.array_equal(own[0,5],effect[0,5,:,5])
        other=(effect.sum(1).transpose(0,2,1)-own)/25
        adjusted=own-other
        U=own.mean(0);M=adjusted.mean(0)
        d=M.diagonal();F=adjusted[:,ii,ii].mean(1)
        rng=np.random.default_rng(220017 if a=='A' else 220018)
        exceed=[0,0,0]
        for b in range(100):
            perms=rng.permuted(np.tile(ii,(999+(b!=0),1)),axis=1)
            exceed[0]+=int(((pred[None,:]==gold[perms]).sum(1)>=hits['omission']).sum())
            for j,mat in enumerate((U,M),1):
                exceed[j]+=int((mat[ii,perms].mean(1)>=mat.diagonal().mean()-1e-10).sum())
        p1,p2,p3=[(1+v)/100000 for v in exceed]
        recovery=hits['omission']>=13 and p1<=.005
        context=bool(U.diagonal().mean()>=.5 and d.mean()>=.5 and (d>0).sum()>=20 and min(F)>0 and max(p2,p3)<=.005)
        measures={}
        for k in 'NEH':
            ans=raw[k]
            valid=lambda v,y:v['stop'] and v['text'].strip()==y
            ok=np.array([[valid(ans[l+'%02d'%i],w) for i,(n,w) in enumerate(labels)] for l in 'XY'])
            if k=='N':original=ok
            seq=np.array([ans[l+'%02d'%i]['ids'][0] for l in 'XY' for i in ii])
            measures[k]=dict(ok=int(ok.sum()),both=int(ok.all(0).sum()),lost=int((original&~ok).sum()),gained=int((ok&~original).sum()),
                cut=sum(not v['stop'] for v in ans.values()),grid_matches=int((seq==t['NEH'.index(k),12:]).sum()))
        lengths=np.linalg.norm(data['flat'].astype(float)[None,:]-data['drop'].astype(float),axis=1)
        byrow=[]
        for i,(n,w) in enumerate(labels):
            byrow.append(dict(label=n,correct=w,predicted=name(pred[i]),rank=int(rank[i]),top5=[words[j] for j in np.argsort(-main[i],kind='stable')[:5]],
                direct=name(predict(data['direct'])[i]),linear=name(predict(data['linear'])[i]),own=float(U[i,i]),elsewhere=float(other[:,i,i].mean()),adjusted=float(d[i]),distance=float(lengths[i])))
        scores[a]=dict(hits=hits,median_rank=float(np.median(rank)),p_alignment=p1,recovery=recovery,context=context,own=float(U.diagonal().mean()),elsewhere=float(other[:,ii,ii].mean()),
            adjusted=float(d.mean()),positive=int((d>0).sum()),families=F.tolist(),p_own=p2,p_context=p3,length_correlation=float(np.corrcoef(lengths,d)[0,1]),
            complete_responses=measures,neutral_top_changes=int((t[0,:12]!=t[1,:12]).sum()),rows=byrow)
        print(a,{k:v for k,v in scores[a].items() if k!='rows'})
    result=dict(recovery=all(r['recovery'] for r in scores.values()),context=all(r['context'] for r in scores.values()),panels=scores)
    write(P/'summary.json',result)
    return result
if __name__=='__main__':score(D/sys.argv[1])
