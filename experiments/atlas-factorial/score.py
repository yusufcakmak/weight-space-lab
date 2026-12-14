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
assert len(k)==160 and set(r)==set(k)==set(z)==set(again)
T,X,J,G=[[i for i in sorted(k) if i[0]==b] for b in 'TXNG']
assert list(map(len,(T,X,J,G)))==[64,64,16,16]
arms=['N','Z','D','S','DS','H','DN','SN']
def ts(i,a):return [r[i][a]['first'],r[i][a]['second']]
def ok(i,a):return ts(i,a)==[f['symbols']['ABCD'.index(k[i]['y'])],f['end']]
def stats(a):
    yes=lambda i:ok(i,a)
    old=lambda i:ok(i,'N')
    count=lambda rows:sum(map(yes,rows))
    delta=lambda rows:[sum(yes(i) and not old(i) for i in rows),sum(old(i) and not yes(i) for i in rows)]
    groups=lambda n:sum(all(map(yes,T[j:j+n])) for j in range(0,64,n))
    return dict(correct=count(T),pairs=groups(2),quads=groups(4),gain=delta(T)[0],lost=delta(T)[1],
        near=count(J),far=count(G),guard_lost=delta(J+G)[1],cross=count(X),cross_lost=delta(X)[1],
        both=sum(yes(i) and yes('X'+i[1:]) for i in T),
        invalid=sum(ts(i,a)[0] not in f['symbols'] or ts(i,a)[1]!=f['end'] for i in k),
        family=[count([i for i in T if int(i[1])==b]) for b in range(4)],
        cities=[count([i for i in T if int(i[2])==b]) for b in range(4)],
        letters={b:delta([i for i in T if k[i]['y']==b]) for b in 'ABCD'})
v={a:stats(a) for a in arms}
checks=dict(zero=sum(ts(i,'Z')==ts(i,'N') for i in k),replay=sum(ts(i,'N')==again[i] for i in k))
e=f['arms']
tech=min(checks.values())==160 and all(read(d/'integrity.json').values()) and all(e[a]['rank']==(2 if a in ('DS','H') else 0 if a=='Z' else 1) for a in e) and all(abs(e[a]['norm']/e['DS']['norm']-1)<1e-6 for a in ('H','DN','SN'))
w=v['DS'];b=v['N']
passed=tech and all(w['correct']>=v[a]['correct']+8 and w['pairs']>=v[a]['pairs']+4 for a in ('N','H')) and all(w['correct']>=v[a]['correct']+2 for a in ('D','S','DN','SN')) and w['quads']>=b['quads']+2 and not (w['lost']+w['guard_lost'])
cross=passed and w['cross']>=b['cross']+4 and not w['cross_lost'] and w['both']>=b['both']+4
signs={ids[0][0]:[sum(z[i][j]*(1 if k[i]['y'] in letters else -1)>0 for i in ids) for j,letters in enumerate(['BD','CD'])] for ids in (T,X)}
summary=dict(technical=tech,main=passed,crossover=cross,checks=checks,signs=signs,arms=v)
if '--write' in sys.argv:
    with (d/'scores.json').open('x') as file:json.dump(summary,file,indent=2)
    with (d/'comparison.csv').open('x',newline='') as file:
        wr=csv.writer(file);wr.writerow(['id','question','expected']+arms)
        for i in sorted(k):wr.writerow([i,p[i].replace('\n',' '),k[i]['y']]+[r[i][a]['text']+(' [cut]' if r[i][a]['finish']=='length' else '') for a in arms])
print(json.dumps(summary,indent=2))
