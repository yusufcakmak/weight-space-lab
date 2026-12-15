"""Precommitted scoring for Lexicon Replication. No model imports."""
from pathlib import Path
import json,math,hashlib,sys
from scope import evidence,prompts,decide
D=Path(__file__).resolve().parent
P=D.parent/'lexicon-transfer'
def read(f):return json.loads(f.read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def ok(v,y):return v['stop'] and v['text'].strip()==y
def compare(a,b):
    w=sorted(set(a)-set(b));l=sorted(set(b)-set(a));n=len(w)+len(l)
    p=min(1.,2*sum(math.comb(n,j) for j in range(min(len(w),len(l))+1))/2**n)
    return dict(wins=w,losses=l,ties=26-n,net=len(w)-len(l),p=p)
def data(d):
    g=lambda k:read(d/(k+'.json'))
    a={k:g(k) for k in 'NGFDWUHRCZ'}
    a['replay']=g('replay')
    lookup=g('reference')['lookup']
    a['L']={i:(dict(text=lookup[i],stop=True,ids=[],input=0) if i in lookup else r) for i,r in a['N'].items()}
    return a
def agg(r,n,key,ix):
    return dict(n=len(ix),ok=sum(ok(r[i],key[i]) for i in ix),
        cut=sum(not r[i]['stop'] for i in ix),
        lost=sorted(i for i in ix if ok(n[i],key[i]) and not ok(r[i],key[i])),
        fix=sorted(i for i in ix if not ok(n[i],key[i]) and ok(r[i],key[i])))
def score(d):
    g=lambda k:read(d/(k+'.json'))
    seal=g('seal')
    for f,h in read(D/'parent.json').items():assert sha(P/f)==h
    for f,h in seal['study'].items():assert sha(D/f)==h
    ts=seal['epoch']
    for item in ['test-seal','route-seal','outcomes']:
        st=g(item);assert ts<=st['epoch'];ts=st['epoch']
        for f,h in st['files'].items():assert sha(d/f)==h
    done=g('complete')
    assert ts<=done['epoch'] and done['weights_and_inputs_unchanged'] and done['restored']
    c=g('candidates');inv=read(D/'scope.json')
    assert seal['common']==sha(d.parent/'freeze.json')
    assert read(d.parent/'freeze.json')['inputs']==seal['study']
    assert c['modelKey']==d.name and c['layer']=={'8b':30,'4b':27}[d.name]
    assert all(c['arms'][v]['rankV']==c['arms'][v]['rankU']==26 for v in 'BH')
    assert c['arms']['Z']['norm']==0 and abs(c['arms']['B']['norm']-c['arms']['H']['norm'])<1e-6
    ids=c['selected'];assert ids==list(inv['allow']) and len(ids)==26
    q=read(D/'questions.json');key=read(D/'key.json');rt=g('routes')
    ref=g('reference');opts=g('prompts')
    rows=read(D/'train.json')['src']
    for i,t in q.items():
        m=evidence(t,inv);assert prompts(t,m)==[opts[i+'0'],opts[i+'1']]
        m.update(decide(m,rt[i]['deltas'],inv));assert m==rt[i]
        if m['on']:
            name,y=rows[ids[m['index']]]
            assert y==ref['lookup'][i] and ref['text'][i]==f'Reference record: ISO 639-2 for {name} is {y}.\n'+t
        else:assert i not in ref['lookup'] and ref['text'][i]==t
    a=data(d)
    assert all(set(v)==set(q)==set(key) for v in a.values())
    sets={v:{v+i for i in ids} for v in 'ABCDXY'}
    sets.update(target=sets['A']|sets['C'],guard=sets['B']|sets['D'],dual=sets['X']|sets['Y'])
    assert set(q)==sets['target']|sets['guard']|sets['dual'] and len(q)==156
    checks={v:sum(a[v][i]['ids']==a['N'][i]['ids'] for i in q) for v in ['Z','replay']}
    checks['gated']=sum(a['W'][i]['ids']==a['U' if rt[i]['on'] else 'N'][i]['ids'] for i in q)
    checks['norm']=sum(all(math.isclose(a[v][i]['trace']['norm'],a['W'][i]['trace']['norm'],rel_tol=.0001,abs_tol=.00001) for v in 'DH') for i in q)
    res={}
    for v in 'NGFDWUHRCL':
        r=a[v];z=res[v]={l:agg(r,a['N'],key,ix) for l,ix in sets.items()}
        for code in ['AC','BD','ABCD','XY']:
            z[code]=[i for i in ids if all(ok(r[l+i],key[l+i]) for l in code)]
        z['pairs']=sum(ok(r[l+i],key[l+i]) and ok(r[w+i],key[w+i]) for i in ids for l,w in ['AB','CD'])
        z['vsG']=agg(r,a['G'],key,sets['target'])
        z['input']=sum(u['input'] for u in r.values())
        z['output']=sum(len(u['ids']) for u in r.values())
    z=res['W'];diff={v:compare(z['AC'],res[v]['AC']) for v in 'GDFHRC'}
    gates=dict(integrity=all(val==156 for k,val in checks.items()),
        absolute=z['target']['ok']>=47,guard=not z['guard']['lost'],native=not z['target']['lost'],retained=not z['vsG']['lost'])
    milestone=all(gates.values())
    paired=milestone and diff['G']['net']>=6 and diff['G']['p']<=.05 and z['target']['ok']-res['H']['target']['ok']>=6
    sparse=paired and diff['D']['net']>=6 and diff['D']['p']<=.05
    dual=gates['integrity'] and z['dual']['ok']>=47 and len(z['XY'])>=21
    mapping=read(D/'bindings.json')['dual']
    wanted=lambda i:mapping[i[1:]] if i.startswith('Y') else i[1:]
    readers={}
    for l in ('target','guard','dual'):
        ix=sets[l]
        readers[l]=dict(activated=sum(rt[i]['on'] for i in ix),
            resolved=sum(rt[i]['choice']==(read(D/'bindings.json')['single'][i[1:]] if l=='guard' else inv['allow'][wanted(i)]) for i in ix),
            read=sum(l!='guard' and ids[a['W'][i]['trace']['index']]==wanted(i) for i in ix) if l!='guard' else None)
    return dict(integrity=checks,gates=gates,milestone=milestone,paired=paired,sparse=sparse,dual=dual,arms=res,diff=diff,readers=readers,probe_tokens=sum(map(len,g('tokens')['probe'].values())))
if __name__=='__main__':print(json.dumps(score(D/('run'+sys.argv[1])/sys.argv[2]),indent=2))
