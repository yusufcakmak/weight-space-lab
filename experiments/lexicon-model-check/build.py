"""Generate a single offline report from audited outputs of both models."""
from pathlib import Path
import csv,io,hashlib,json
D=Path(__file__).resolve().parent;P=D/'run1';A=D.parent/'lexicon-column-audit/run1';B=D.parent/'lexicon-cache-crossover/run1'
read=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert __debug__
def verify(p):
    audit=read(p/'audit.json')
    assert all(sha(p/f)==h for f,h in audit['hashes'].items())
    return read(p/'summary.json')
models={};errors=[]
for label,main,cross in [('8B',A,B),('4B',P,D/'cross')]:
    models[label]=dict(main=verify(main),cross=verify(cross))
    for a in 'AB':
        panel=main/a
        assert all(sha(panel/f)==h for f,h in read(panel/'sealed.json')['files'].items())
        N=read(panel/'N.json');E=read(panel/'E.json');truth=read(D/'key.json')[a]
        for i,r in sorted(N.items()):
            n,w=truth[int(i[1:])]
            if r['stop'] and r['text'].strip()==w and not (E[i]['stop'] and E[i]['text'].strip()==w):
                errors.append(dict(name=n,gold=w,model=label,id=a+i,answer=E[i]['text']))
assert len(errors)==9
assert all(r['main']['recovery'] for r in models.values()) and models['8B']['main']['context'] and not models['4B']['main']['context']
assert all(q['p_alignment']==q['p_context']==q['p_own']==.00001 for m in models.values() for q in m['main']['panels'].values())
copy=read(D/'copy.json');assert all(sha(D/k)==v for k,v in copy.pop('bindings').items())
doc=(D/'template.html').read_text()
audit=copy.pop('audit')
for k,v in copy.items():doc=doc.replace('@@'+k+'@@',v)
doc=doc.replace('@@DATA@@',json.dumps(dict(models=models,matched=read(P/'matched.json'),errors=errors,audit=audit),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
assert '@@' not in doc
f=P/'index.html'
if f.exists():assert f.read_text()==doc
else:
    with f.open('x') as out:out.write(doc)
print('OK',len(doc),f)
