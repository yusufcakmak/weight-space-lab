from pathlib import Path
import json,csv,hashlib,math,sys
D=Path(__file__).resolve().parent;P=D/sys.argv[1];Q=D.parent/'lexicon-column-audit/run1/A'
read=lambda p:json.loads(p.read_text())
get=lambda k:read(P/(k+'.json'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert __debug__ and get('base')['lock']==sha(P/'lock.json')
assert all(sha(D/k)==h for k,h in get('lock')['inputs'].items())
seal=get('sealed')
assert all(sha(P/(n+'.json'))==h for n,h in get('pre').items()) and seal['pre']==sha(P/'pre.json')
assert all(sha(P/(n+'.json'))==h for n,h in seal['arms'].items())
raw={k:get(k) for k in seal['arms']}
logged={k:{} for k in raw}
for name,h in seal['batches'].items():
    f=P/'batches'/name;assert sha(f)==h
    z=read(f);a=z['arm'];session=P/z['session']
    start=read(session/'start.json');end=read(session/'end.json')
    assert z['pre']==seal['pre'] and start['base']==get('pre')['base']
    assert get('lock')['epoch']<start['epoch']<=z['epoch']<=end['epoch']
    assert end['unchanged'] and end['restored'] and not set(z['rows'])&set(logged[a])
    logged[a].update(z['rows'])
assert raw==logged and raw['N']==raw['Z']==raw['replay']
q=read(D/'questions.json');key=read(D/'key.json')
assert len(q)==158 and all(set(raw[k])==set(q) for k in raw) and len(raw)==7
def hit(k,i):return raw[k][i]['stop'] and raw[k][i]['text'].strip()==key[i][1]
def first(k,i):return raw[k][i]['ids'][0]
for i in q:
    assert first('F',i)==first('E',i) and first('C',i)==first('N',i)
    if first('E',i)==first('N',i):
        assert raw['N'][i]==raw['F'][i] and raw['E'][i]==raw['C'][i]
def stats(ids):
    def arm(k):
        return dict(n=len(ids),ok=sum(hit(k,i) for i in ids),
            gain=[i for i in ids if hit(k,i) and not hit('N',i)],
            loss=[i for i in ids if hit('N',i) and not hit(k,i)],
            cut=sum(not raw[k][i]['stop'] for i in ids),changes=sum(raw[k][i]['ids']!=raw['N'][i]['ids'] for i in ids))
    return {k:arm(k) for k in 'NEHFC'}
t=[i for i in q if i[1] in 'XY'];g=[i for i in q if i[1]=='G'];r=[i for i in q if i[1]=='R']
assert (len(t),len(g),len(r))==(104,52,2)
groups={'target':t,'guard':g,'old':r}
for a in 'AB':
    groups[a]=[i for i in t if i[0]==a];groups[a+'G']=[i for i in g if i[0]==a]
s={k:stats(ids) for k,ids in groups.items()};T=s['target'];G=s['guard']
replica=all(raw[k][i]==read(Q/(k+'.json'))[i[2:]] for k in 'NE' for i in r)
cross=replica and all(hit('F',i) and not hit('C',i) and first('E',i)==first('N',i) and raw['F'][i]==raw['N'][i] and raw['C'][i]==raw['E'][i] for i in r)
def complete(k):return {i[0]+i[2:] for i in t if i[1]=='X' and hit(k,i) and hit(k,i[0]+'Y'+i[2:])}
pairs={k:complete(k) for k in 'NEHFC'}
b=len(pairs['F']-pairs['E']);c=len(pairs['E']-pairs['F'])
p=min(1.,2*sum(math.comb(b+c,j) for j in range(min(b,c)+1))/2**(b+c))
adv=dict(gained=b,lost=c,net=b-c,sign=p,pass_rule=b-c>=6 and p<=.05 and not any(hit('E',i) and not hit('F',i) for i in t+g))
checks=dict(gain=T['F']['ok']>=max(T['N']['ok'],T['H']['ok'])+8,
    by_panel=all(s[a]['F']['ok']>s[a]['N']['ok'] for a in 'AB'),
    no_new_loss=not (T['F']['loss']+G['F']['loss']),opportunity=G['N']['ok']>=20 and T['N']['ok']<=96)
result=dict(old_replicated=replica,old_cache_contrast=cross,engineering=all(checks.values()),checks=checks,added_value=adv,
    pairs={k:len(v) for k,v in pairs.items()},stats=s,shared_first=sum(first('N',i)==first('E',i) for i in t+g))
f=P/'summary.json'
if f.exists():assert read(f)==result
else:
    with f.open('x') as fs:json.dump(result,fs,indent=2)
print({k:v for k,v in result.items() if k!='stats'})
for panel,arms in s.items():print(panel,{k:(v['ok'],len(v['gain']),len(v['loss']),v['cut']) for k,v in arms.items()})
