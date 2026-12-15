"""Build a self-contained offline view of the audited data. Copy depends on the observed results."""
import json,sys,hashlib,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent;P=D/sys.argv[1]
def read(p):return json.loads(p.read_text())
audit=read(P/'audit.json')
assert __debug__ and audit['confirmed']
assert all(hashlib.sha256((P/f).read_bytes()).hexdigest()==h for f,h in audit['hashes'].items())
study=read(P/'summary.json')
pool=sorted(read(D/'vocabulary.json'))
extra={}
for a in 'AB':
    neutral=[]
    for f in (P/a/'batches').glob('grid*.npz'):
        with np.load(f,allow_pickle=False) as b:
            z=b['z']
            for j,i in enumerate(b['ids'].tolist()):
                if i.startswith('P'):neutral.append(z[:,j].astype(float))
    assert len(neutral)==12
    means=np.mean(neutral,axis=0)
    effects=means[1]-means[3:29]
    rows=study['panels'][a]['rows']
    idx=[pool.index(r['correct']) for r in rows]
    top=[[float(effects[i,pool.index(t)]) for t in r['top5']] for i,r in enumerate(rows)]
    extra[a]=dict(matrix=effects[:,idx].round(6).tolist(),top=top)
html=(D/'template.html').read_text()
copy=read(D/'copy.json');assert copy.pop('summary_hash')==audit['hashes']['summary.json']
for k,v in copy.items():html=html.replace('@@'+k+'@@',v)
html=html.replace('@@DATA@@',json.dumps(dict(study=study,audit=audit,extra=extra),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
assert '@@' not in html
f=P/'index.html'
if f.exists():assert f.read_text()==html
else:
    with f.open('x') as stream:stream.write(html)
print(f,len(html))
