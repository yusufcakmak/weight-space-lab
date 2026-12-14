"""Independent text-key, transition, logit and integrity recount. Python standard library only."""
from pathlib import Path
import json,sys,csv,statistics,hashlib,math
h=Path(__file__).resolve().parent;d=h/('run'+sys.argv[1])
load=lambda p:json.loads(p.read_text())
key=load(h/'key.json');q={v['id']:v['q'] for v in load(h/'prompts.json')}
sets={prefix:sorted(i for i in q if i[0]==prefix) for prefix in 'TXNGV'}
T,X,N,G,V=sets.values()
train=load(h/'training.json')
past=train['fit']+train['protect']+sum((load(h.parent/name/'prompts.json') for name in ('atlas-depth','atlas-components','atlas-factorial')),[])
assert not {v['q'] for v in past}&set(q.values())
assert len(set(q.values()))==144
assert all(c not in row['q'] for c in 'Oslo Venice Madrid Vienna Athens Lisbon Zurich Brussels'.split() for row in past)
held=load(h.parent/'atlas-components'/'training.json')['validation']
for i in V:assert any(r['q']==q[i] and r['y']==key[i]['y'] for r in held)
for i in X:assert q[i].splitlines()[0]==q['T'+i[1:]].splitlines()[0]
for i in N:assert q[i].splitlines()[0] in [q[j].splitlines()[0] for j in T]
# independent parsing below
import re
cells=set()
for i in T+X+N+G:
    s=q[i].lower()
    if i[0]=='G':
        if 'parity' in s:
            number=int(re.search(r'\d+',s)[0])
            answer='C' if number%2 else 'D'
        else:
            word=s.split('"')[1]
            assert word in 'duck beige teal eagle crimson mouse camel navy'.split()
            answer='A' if word in ['duck','eagle','mouse','camel'] else 'B'
    else:
        stem,instr=s.splitlines()
        x,y=re.findall(r'\b(?:oslo|venice|madrid|vienna|athens|lisbon|zurich|brussels)\b',stem)
        if i[0]=='N':
            who=re.search(r'was (\w+) written first or second',instr)[1]
            answer='AB'[[x,y].index(who)]
        else:
            pairs=[(f'picks you up at {x}',f'takes you to {x}'),(f'{x} in the from',f'{x} in the to'),
                   (f'pulls out of {x}',f'arrives in {x}'),(f'{x} is the first',f'{x} is the last')]
            matches=[(j,t) for j,pair in enumerate(pairs) for t,pattern in enumerate(pair) if pattern in stem]
            assert len(matches)==1
            form,second=matches[0]
            temporary=bool(re.search(r'one-day detour|temporary|one weekend only',stem))
            assert temporary!=bool(re.search(r'standard daily|regular service|usual',stem))
            marker=('temporary change' if temporary else 'normal')+', '+('second' if second else 'first')+' city is departure.'
            assert instr.count(marker)==1
            answer=instr.split(' = '+marker)[0][-1].upper()
            assert answer==('ABCD' if i[0]=='T' else 'BADC')[2*temporary+second]
            if i[0]=='T':cells.add((form,x,y,temporary,second))
    assert answer==key[i]['y'],i
assert len(cells)==64
if '--check' in sys.argv:print('Verified 144 prompts, key and splits.');sys.exit()
s=load(d/'scores.json');r=load(d/'answers.json');replay=load(d/'replay.json');seal=load(d/'seal.json')
for name,digest in seal['inputs'].items():
    if name.endswith(('.py','.md')) or name in ['training.json','key.json','prompts.json']:
        assert hashlib.sha256((h/name).read_bytes()).hexdigest()==digest
with (d/'comparison.csv').open() as f:csvrows={x['id']:x for x in csv.DictReader(f)}
assert len(csvrows)==len(r)==144
for i in q:
    assert csvrows[i]['question']==q[i].replace('\n',' ') and csvrows[i]['expected']==key[i]['y']
    for arm in ('N','Z'):assert replay[i]==[r[i][arm]['first'],r[i][arm]['second']]
def right(i,a):
    out=r[i][a]
    assert csvrows[i][a]==out['text']+(' [cut]' if out['finish']=='length' else '')
    return out['finish']=='stop' and out['text']==key[i]['y']
def gap(i,a):
    v=dict(zip('ABCD',r[i][a]['logits']));y=key[i]['y'];pair='AB' if y in 'AB' else 'CD'
    return (v[y]-v[pair.replace(y,'')],max(v[c] for c in pair)-max(v[c] for c in v if c not in pair),
            v[y]-max(v[c] for c in v if c!=y))
base={i for i in q if right(i,'N')}
extra={}
for a,m in s['arms'].items():
    good={i for i in q if right(i,a)}
    assert [len(good&set(ids)) for ids in sets.values()]==[m[k] for k in ['correct','cross','near','far','dev']]
    assert m['pairs']==sum(i[-1] in '02' and i in good and i[:-1]+str(int(i[-1])+1) in good for i in T)
    assert m['normal']==sum(i in good and key[i]['y'] in 'AB' for i in T)
    assert m['temporary']==sum(i in good and key[i]['y'] in 'CD' for i in T)
    assert m['family']==[sum(i in good and i[1]==str(j) for i in T) for j in range(4)]
    fixed=sorted((good-base)&set(T));lost=sorted((base-good)&set(T));guards=sorted((base-good)&set(N+G))
    assert [len(fixed),len(lost),len(guards),len((base-good)&set(X))]==[m['gain'],m['lost'],m['guard_lost'],m['cross_lost']]
    diff={i:[v-b for v,b in zip(gap(i,a),gap(i,'N'))] for i in q}
    for name,ids,index,absolute in [('direction',T,0,0),('service_drift',T,1,1),('strongest',T,2,0),('guard_drift',N+G,0,1),('near_drift',N,0,1),('far_drift',G,0,1),('dev_direction',V,0,0)]:
        assert math.isclose(m[name],statistics.mean(abs(diff[i][index]) if absolute else diff[i][index] for i in ids),abs_tol=1e-7)
    extra[a]=dict(fixed=fixed,lost=lost,guard_lost=guards,service_falls=sum(diff[i][1]<0 for i in T),service_worst=min(diff[i][1] for i in T),
      mean_by_family=[statistics.mean(abs(diff[i][1]) for i in T if int(i[1])==j) for j in range(4)],
      direction_by_family=[statistics.mean(diff[i][0] for i in T if int(i[1])==j) for j in range(4)],
      cross_fixed=sorted((good-base)&set(X)),cross_lost=sorted((base-good)&set(X)),
      both_codes=sum(i in good and 'T'+i[1:] in good for i in X))
print(json.dumps(extra,indent=2))
