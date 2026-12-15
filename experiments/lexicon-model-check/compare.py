"""Recalculate the two native and identical-spelling rankings directly from the 12 neutral measurements. No MLX."""
from pathlib import Path
import numpy as np,hashlib,json,csv,io
D=Path(__file__).resolve().parent
A=D.parent/'lexicon-column-audit';P=D/'run1'
def read(f):return json.loads(f.read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def save(f,data):
    if f.exists():assert f.read_bytes()==data
    else:
        with f.open('xb') as out:out.write(data)
assert __debug__ and all(sha(D.parent/n)==h for n,h in read(D/'parents.json').items())
common=read(D/'common.json')
assert common==sorted(set(read(A/'vocabulary.json'))&set(read(D/'vocabulary.json'))) and len(common)==2596
for f in ['key.json','panelA.json','panelB.json','fit.py','refit.json']:assert sha(D/f)==sha(A/f)
rows=[];stats={}
for name,src in [('8B',A),('4B',D)]:
    p=src/'run1';sg=read(p/'summary.json')
    assert all(sha(p/k)==h for k,h in read(p/'audit.json')['hashes'].items())
    pool=sorted(read(src/'vocabulary.json'));subset=[pool.index(w) for w in common]
    stats[name]={}
    for a in 'AB':
        panel=p/a;metric=sg['panels'][a]
        assert all(sha(panel/f)==h for f,h in read(panel/'sealed.json')['files'].items())
        neutral={}
        for f in sorted((panel/'batches').glob('grid-*.npz')):
            with np.load(f,allow_pickle=False) as z:
                arr=z['z']
                for j,k in enumerate(z['ids'].tolist()):
                    if k[0]=='P':
                        assert k not in neutral
                        neutral[k]=arr[:,j].astype(float)
        assert len(neutral)==12
        z=np.mean(list(neutral.values()),axis=0)
        drops=z[1]-z[3:29]
        y=read(D/'key.json')[a]
        def winner(scores,labels):
            m=scores.max()
            return labels[int(scores.argmax())] if (scores==m).sum()==1 else None
        variants=[]
        for j,(n,word) in enumerate(y):
            native=winner(drops[j],pool);restricted=winner(drops[j,subset],common)
            r=metric['rows'][j];assert native==r['predicted'] and n==r['label'] and word==r['correct']
            rank=int((drops[j,subset]>=drops[j,pool.index(word)]).sum())
            row=dict(model=name,panel=a,label=n,code=word,native=native,native_rank=r['rank'],common=restricted,common_rank=rank,
               direct=r['direct'],matching=r['own'],other=r['elsewhere'],extra=r['adjusted'])
            variants.append(row);rows.append(row)
        matches=sum(v['common']==v['code'] for v in variants)
        assert sum(v['native']==v['code'] for v in variants)==metric['hits']['omission']
        stats[name][a]=dict(common_hits=matches,common_pool=len(common),native_pool=len(pool),native_hits=metric['hits']['omission'],direct=metric['hits']['direct'],larger_on_matching=metric['positive'])
        print(name,a,stats[name][a])
for a,b in zip(rows[:52],rows[52:]):assert a['code']==b['code'] and a['label']==b['label']
text=io.StringIO();w=csv.DictWriter(text,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
save(P/'matched.csv',text.getvalue().encode('utf-8-sig'))
save(P/'matched.json',json.dumps(stats,indent=2).encode())
