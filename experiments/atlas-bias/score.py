from pathlib import Path
import json,hashlib,sys
h=Path(__file__).resolve().parent
p=h/('run'+sys.argv[1])
def read(f):return json.loads(f.read_text())
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
s=read(p/'seal.json')
t=read(p/'test-seal.json')
c=read(p/'complete.json')
f=read(p/'frozen.json')
assert __debug__ and s['epoch']<=f['epoch']<=t['epoch']
for file in ('test.py','score.py','prepare.py','protocol.md','training.json','prompts.json','key.json'):
    assert digest(h/file)==s['inputs'][file]
assert digest(p/'answers.jsonl')==c['rows_sha'] and digest(p/'frozen.json')==t['candidate']
assert len(c['replay'])==6 and all(c['replay'].values())
assert read(p/'integrity.json')==dict(unchanged=True,restored=True,noop=[144])
labels=read(h/'key.json')
ids=dict(zip(f['labels'],f['symbols']))
raw=[json.loads(l) for l in (p/'answers.jsonl').read_text().splitlines()]
r={(z['arm'],z['id']):z for z in raw}
assert len(raw)==len(r)==1152 and all(r['A',q]['tokens']==r['Z',q]['tokens'] for q in labels)
def norm(s):return ''.join(x for x in s.casefold() if x.isalnum())
def ok(a,q):return r[a,q]['finish']=='stop' and norm(r[a,q]['final'])==norm(labels[q])
def ts(a,q):return r[a,q]['tokens']
def subset(g):return [q for q in labels if q[0] in g]
def losses(a,b):return [q for q in subset('OMCG') if ok(a,q) and not ok(b,q)]
over=[q for q in subset('FV') if ts('F',q)[0]==ids[labels[q]] and not ok('F',q) and len(ts('F',q))>1 and ts('F',q)[1]!=f['end']]
stats={}
for a in 'AFEBHSCZ':
    d={g:sum(ok(a,q) for q in subset(g)) for g in ('F','V','FV','O','M','C','G','OMCG')}
    d.update(lost_A=losses('A',a),lost_F=losses('F',a),
        restored=[q for q in over if ts(a,q)==[ids[labels[q]],f['end']]],
        first=sum(ts(a,q)[0]==ids[labels[q]] for q in subset('FV')),
        changed=[q for q in subset('FV') if ts(a,q)[0]!=ts('F',q)[0]],
        blank=[q for q in labels if not r[a,q]['final']],cut=[q for q in labels if r[a,q]['finish']!='stop'])
    stats[a]=d
def vec(a):
    d=stats[a]
    return [d['FV'],d['OMCG'],-len(d['lost_F'])]
def dominates(a,b):return all(x>=y for x,y in zip(vec(a),vec(b))) and vec(a)!=vec(b)
verdict='E' if dominates('E','B') else 'B' if dominates('B','E') else 'tie' if vec('E')==vec('B') else 'tradeoff'
print(json.dumps(dict(verdict=verdict,overruns=over,stats=stats),indent=2))
