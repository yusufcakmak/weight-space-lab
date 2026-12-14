"""Recount after all model output is sealed."""
from pathlib import Path
import sys,hashlib,json,csv
h=Path(__file__).resolve().parent;d=h/('run'+sys.argv[1])
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=read(d/'seal.json');f=read(d/'frozen.json');c=read(d/'complete.json');t=read(d/'test-seal.json')
for n,v in c['hashes'].items():assert sha(d/n)==v
for n,v in s['inputs'].items():
    if (h/n).exists():assert sha(h/n)==v
assert t['candidate']==sha(d/'frozen.json') and s['epoch']<f['epoch']<=t['epoch']<c['epoch']
k=read(h/'key.json');r=read(d/'answers.json');z=read(d/'readouts.json');again=read(d/'replay.json')
p={x['id']:x['q'] for x in read(h/'prompts.json')}
assert len(k)==144 and set(r)==set(k)==set(z)==set(again)
T,X,J,G,V=[[i for i in sorted(k) if i[0]==b] for b in 'TXNGV']
assert list(map(len,(T,X,J,G,V)))==[64,32,16,16,16]
arms=['N','Z','U','P','M','H']
def ts(i,a):return [r[i][a]['first'],r[i][a]['second']]
def ok(i,a):return ts(i,a)==[f['symbols']['ABCD'.index(k[i]['y'])],f['end']]
def margins(i,a):
    w=r[i][a]['logits'];y='ABCD'.index(k[i]['y'])
    return (w[y]-w[y^1],max(w[y],w[y^1])-max(w[y^2],w[y^3]),w[y]-max(w[j] for j in range(4) if j!=y))
def stats(a):
    yes=lambda i:ok(i,a)
    old=lambda i:ok(i,'N')
    count=lambda rows:sum(map(yes,rows))
    avg=lambda rows,j,ab=False:sum((abs if ab else float)(margins(i,a)[j]-margins(i,'N')[j]) for i in rows)/len(rows)
    losses=lambda rows:sum(old(i) and not yes(i) for i in rows)
    return dict(correct=count(T),pairs=sum(yes(i) and yes(j) for i,j in zip(T[::2],T[1::2])),
      gain=sum(yes(i) and not old(i) for i in T),lost=losses(T),near=count(J),far=count(G),
      guard_lost=losses(J+G),cross=count(X),cross_lost=losses(X),dev=count(V),
      direction=avg(T,0),service_drift=avg(T,1,True),guard_drift=avg(J+G,0,True),strongest=avg(T,2),
      near_drift=avg(J,0,True),far_drift=avg(G,0,True),dev_direction=avg(V,0),
      normal=count(T[::4]+T[1::4]),temporary=count(T[2::4]+T[3::4]),
      family=[count([i for i in T if int(i[1])==b]) for b in range(4)],
      invalid=sum(ts(i,a)[0] not in f['symbols'] or ts(i,a)[1]!=f['end'] for i in k))
v={a:stats(a) for a in arms}
checks=dict(zero=sum(ts(i,'Z')==ts(i,'N') for i in k),replay=sum(ts(i,'N')==again[i] for i in k))
e=f['arms']
tech=min(checks.values())==144 and all(read(d/'integrity.json').values()) and all(e[a]['rank']==int(a!='Z') for a in e) and all(abs(e[a]['norm']/e['P']['norm']-1)<1e-6 for a in ('H','M'))
w=v['P'];b=v['N']
margin=tech and all(v[a]['service_drift']>0 and w['service_drift']<=.75*v[a]['service_drift'] and w['guard_drift']<=v[a]['guard_drift'] for a in ['U','M']) and w['direction']>=.75*v['U']['direction']>0 and not w['guard_lost']
passed=margin and all(w['correct']>=v[a]['correct']+4 and w['pairs']>=v[a]['pairs']+2 for a in ('N','H')) and w['correct']>=v['U']['correct'] and not w['lost']
cross=passed and w['cross']>=b['cross']+2 and not w['cross_lost']
summary=dict(technical=tech,margin=margin,behavioral=passed,transfer=cross,checks=checks,arms=v)
if '--write' in sys.argv:
    with (d/'scores.json').open('x') as file:json.dump(summary,file,indent=2)
    with (d/'comparison.csv').open('x',newline='') as file:
        wr=csv.writer(file);wr.writerow(['id','question','expected']+arms)
        for i in sorted(k):wr.writerow([i,p[i].replace('\n',' '),k[i]['y']]+[r[i][a]['text']+(' [cut]' if r[i][a]['finish']=='length' else '') for a in arms])
print(json.dumps(summary,indent=2))
