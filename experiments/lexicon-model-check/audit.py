"""Independent CPU checks for the stored arrays, generation and classification. No score.py imports."""
from pathlib import Path
import numpy as np,sys,hashlib,json,csv,math,re
from tokenizers import Tokenizer
D=Path(__file__).resolve().parent;P=D/sys.argv[1]
assert __debug__ and sys.argv[1].isalnum()
read=lambda p:json.loads(p.read_text())
def sha(p):
    with p.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
tokpath=D.parents[2]/'wsp-lab/models/qwen3.5-4b-mlx-bf16/tokenizer.json'
model=read(P/'base.json')
assert sha(tokpath)==model['model']['tokenizer.json']
tok=Tokenizer.from_file(str(tokpath));decode=lambda ids:tok.decode(ids,skip_special_tokens=False)
vocab=read(D/'vocabulary.json');pool=sorted(vocab)
assert len(pool)==3338 and pool==sorted(w for w in tok.get_vocab() if re.fullmatch('[a-z]{3}',w))
assert all(decode([vocab[w]])==w for w in pool)
answer=read(D/'key.json')
source=read(D.parent/'lexicon-replication/source.json')
assert answer['A']==source['targets']
oldtrain=read(D.parent/'lexicon-replication/train.json')
fresh=read(D.parent/'lexicon-transfer/source.json')['fresh']
assert answer['B']==[r for r in oldtrain['neg'].values() if r in fresh and r[1] in read(D.parent/'lexicon-column-audit/vocabulary.json')][:26]
assert len({w for group in answer.values() for n,w in group})==52
assert model['lock']==sha(P/'lock.json')
assert all(sha(D/f)==h for f,h in read(P/'lock.json')['inputs'].items())
out=read(P/'summary.json');preds=read(P/'predictions.json')
manifest={n:sha(P/n) for n in ['lock.json','base.json','predictions.json','summary.json']}
A=[];sessions=[];answers=[]
for s in sorted(P.glob('session*')):
    e=read(s/'end.json');assert e['restored'] and e['unchanged']
    sessions.append(e)
assert sum(o['measured'] for o in sessions)==4360
for a in 'AB':
    p=P/a;report=out['panels'][a];gold=[w for n,w in answer[a]];idx=[pool.index(w) for w in gold]
    seal=read(p/'sealed.json');manifest[a+'/sealed.json']=sha(p/'sealed.json')
    assert all(sha(p/n)==h for n,h in seal['files'].items())
    recorded=read(p/'vectors.json');eos=set(recorded['eos'])
    with np.load(p/'directions.npz',allow_pickle=False) as z:
        V=z['V'];real=V.astype('float64')
        assert hashlib.sha256(V.tobytes()).hexdigest()==recorded['spec']['hashes'][1]
        norm=1.25*np.median(np.sqrt((real**2).sum(0)))
        def vec(v):return (v*(norm/np.sqrt((v*v).sum()))).astype('float32')
        v=vec(real.mean(1))
        assert np.allclose(v,z['flat'],rtol=1e-6,atol=1e-7)
        assert np.array_equal(np.sort(z['flat']),np.sort(z['H']))
        if a=='A':assert recorded['spec']==read(D.parent/'lexicon-replication/run1/4b/candidates.json')['arms']['B']
        for j in range(26):
            x=vec((real.sum(1)-real[:,j])/25)
            assert np.allclose(x,z['drop'][j],rtol=1e-6,atol=1e-7)
            assert abs(np.linalg.norm(z['drop'][j].astype('float64'))-norm)<.00002
        for label in ('direct','linear'):
            top=[pool[r.argmax()] if (r==r.max()).sum()==1 else None for r in z[label]]
            assert top==[r[label] for r in report['rows']]
            assert sum(v==k for v,k in zip(top,gold))==report['hits'][label]
    questions=read(D/('panel'+a+'.json'))
    enc=read(p/'tokens.json');train=read(p/'train_tokens.json')
    assert recorded['layer']==27
    assert all(tok.encode(msg,add_special_tokens=False).ids==enc[i] for i,msg in read(p/'rendered.json').items())
    assert len(train)==490 and not set(map(tuple,enc.values()))&set(map(tuple,train.values()))
    z={};maxima={}
    for f in sorted((p/'batches').glob('grid*.npz')):
        with np.load(f,allow_pickle=False) as batch:
            m=batch['z'];t=batch['top']
            assert np.array_equal(m[0],m[-1]) and np.array_equal(t[0],t[-1])
            for j,i in enumerate(batch['ids'].tolist()):
                assert i not in z and questions[i] in decode(enc[i])
                z[i]=m[:,j,:].astype(float);maxima[i]=t[:,j]
    assert len(z)==64
    for i in sorted(z):
        if i[0]=='P':
            for w in gold:assert not re.search(r'\b'+w+r'\b',decode(enc[i]),re.I)
        else:
            n,w=answer[a][int(i[1:])]
            assert n in questions[i] and not re.search(r'\b'+w+r'\b',decode(enc[i]),re.I)
    neutral=[z[i] for i in sorted(z) if i.startswith('P')]
    U=np.empty((26,26));C=U.copy();M=U.copy()
    def at(r):return pool[r.argmax()] if (r==r.max()).sum()==1 else None
    for j,w in enumerate(gold):
        row=report['rows'][j]
        for fam,sub in enumerate((neutral,neutral[:6],neutral[6:])):
            gap=sum(d[1] for d in sub)/len(sub)-sum(d[3+j] for d in sub)/len(sub)
            assert at(gap)==preds[a][fam][j]
            if not fam:
                assert row['predicted']==at(gap) and row['rank']==sum(gap>=gap[idx[j]])
                assert row['correct']==w
        per={}
        for i,q in z.items():
            if i.startswith('P'):continue
            deficit=q[3:29,idx].mean(1)-q[3:29,idx[j]]
            per[i]=(deficit-deficit.mean())*26/25
        U[j]=np.mean([r for i,r in per.items() if int(i[1:])==j],axis=0)
        C[j]=np.mean([r for i,r in per.items() if int(i[1:])!=j],axis=0)
        M[j]=U[j]-C[j]
        assert all(abs(row[l]-x)<1e-7 for l,x in [('own',U[j,j]),('elsewhere',C[j,j]),('adjusted',M[j,j])])
    top=preds[a][0]
    ok=sum(guess==truth for guess,truth in zip(top,gold))
    assert report['hits']['omission']==ok and report['hits']['top5']==sum(r['rank']<=5 for r in report['rows'])
    assert report['positive']==sum(M.diagonal()>0) and abs(report['adjusted']-np.trace(M)/26)<1e-7
    assert abs(report['own']-np.trace(U)/26)<1e-7
    rng=np.random.default_rng(dict(A=220017,B=220018)[a])
    perm=rng.permuted(np.repeat(np.arange(26)[None,:],99999,axis=0),axis=1)
    # Reconstruct counts without importing the frozen scoring functions.
    agreement=(np.array([gold.index(t) if t in gold else -1 for t in top])[None,:]==perm).sum(axis=1)
    probs=[(1+int((agreement>=ok).sum()))/100000]
    for mat in (U,M):
        sim=sum(mat[i,perm[:,i]] for i in range(26))/26
        probs.append((1+int((sim>=np.trace(mat)/26-1e-10).sum()))/100000)
    assert probs==[report[k] for k in ('p_alignment','p_own','p_context')]
    passed=ok>=13 and probs[0]<=.005
    adjusted=bool(np.trace(U)/26>=.5 and np.trace(M)/26>=.5 and (M.diagonal()>0).sum()>=20 and min(report['families'])>0 and max(probs[1:])<=.005)
    assert (passed,adjusted)==(report['recovery'],report['context'])
    raw={k:read(p/(k+'.json')) for k in ('N','E','H','Z','replay')}
    assert raw['N']==raw['Z']==raw['replay']
    stops=0;counts={};pairs={};match=0
    for k in raw:
        hits=[]
        for i,item in sorted(raw[k].items()):
            seq=item['ids'];stop=seq[-1] in eos
            assert eos.isdisjoint(seq[:-1]) and item['stop']==stop and (stop or len(seq)==6)
            text=decode(seq[:-1] if stop else seq)
            assert text==item['text'];stops+=int(stop)
            yes=stop and text.strip()==gold[int(i[1:])]
            hits.append(yes)
            same=seq[0]==maxima[i][{'N':0,'E':1,'H':2,'Z':29,'replay':0}[k]]
            match+=int(same)
            answers.append(dict(panel=a,question_id=i,question=questions[i],expected=gold[int(i[1:])],arm=k,answer=text,normal_stop=stop,correct=yes,ids=' '.join(map(str,seq)),grid_first_token_equal=bool(same)))
        counts[k]=sum(hits);pairs[k]=sum(x and y for x,y in zip(hits[:26],hits[26:]))
        if k in 'NEH':
            current=report['complete_responses'][k]
            assert (counts[k],pairs[k])==(current['ok'],current['both'])
    A.append(dict(panel=a,readout=ok,conditional_p=probs,complete_decodes=260,normal_stops=stops,first_matches=match,zero_replay=52,grid=64*30,counts=counts))
    print('audit',A[-1])
assert all(s['recovery'] for s in out['panels'].values())==out['recovery']
assert all(s['context'] for s in out['panels'].values())==out['context']
def save(n,s):
    f=P/n
    if f.exists():assert f.read_bytes()==s
    else:
        with f.open('xb') as b:b.write(s)
import io
for name,rows in [('answers.csv',answers),('columns.csv',[dict(panel=k,**r) for k in 'AB' for r in out['panels'][k]['rows']])]:
    csvfile=io.StringIO()
    writer=csv.DictWriter(csvfile,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    save(name,csvfile.getvalue().encode('utf-8-sig'));manifest[name]=sha(P/name)
save('audit.json',json.dumps(dict(confirmed=True,panels=A,sessions=sessions,hashes=manifest),indent=2).encode())
