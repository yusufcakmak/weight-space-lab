"""CPU-only text audit after inference, plus error decomposition."""
from pathlib import Path
from collections import Counter
import sys,csv,json,hashlib
h=Path(__file__).resolve().parent;d=h/('run'+sys.argv[1])
load=lambda p:json.loads(p.read_text())
key=load(h/'key.json')
q={r['id']:r['q'] for r in load(h/'prompts.json')}
training=load(h/'training.json')
old=h.parent/'atlas-components'
past=load(old/'prompts.json')+load(h.parent/'atlas-depth'/'prompts.json')+training['fit']+training['validation']
assert not set(q.values()).intersection({r['q'] for r in past}|set(training['protect']))
assert len(set(q.values()))==160
for r in training['fit']+training['validation']:
    assert r['y'] in 'ABCD'
def route(i):
    stem,code=q[i].splitlines()
    x,y=[('Lausanne','Warsaw'),('Verona','Basel'),('Dublin','Seville'),('Genoa','Prague')][int(i[2])]
    assert stem.index(x)<stem.index(y)
    assert all(x not in row['q'] and y not in row['q'] for row in past)
    first=any(t in stem for t in ['is where you board and','as its origin and','sets out from '+x,'start their trip at '+x])
    second=any(t in stem for t in ['is where you leave the train and','as its destination and','setting out from '+y,'start their trip at '+y])
    assert first!=second
    temp='temporary' in stem
    assert temp!=any(t in stem for t in ['normal','regular','usual'])
    if i[0]=='N':
        return 'A' if 'position of '+x+' in' in code else 'B'
    codeword=('temporary change' if temp else 'normal')+', '+('first' if first else 'second')+' city is departure.'
    assert code.count(codeword)==1
    letter=code.split(' = '+codeword)[0][-1]
    if i[0]=='T':
        assert q['X'+i[1:]].splitlines()[0]==stem
        assert letter=='ABCD'[int(i[3])]
    if i[0]=='X':assert letter=='BADC'[int(i[3])]
    return letter
for i,text in q.items():
    if i.startswith('G'):
        word=text.splitlines()[0].split()[-1][:-1]
        if word.isdigit():expected='C' if int(word)%2 else 'D'
        else:
            assert word in 'lion magenta cyan goat turquoise deer whale maroon'.split()
            expected='B' if word in ['magenta','cyan','turquoise','maroon'] else 'A'
    else:expected=route(i)
    assert expected==key[i]['y'],i
print_ok={'prompts':len(q),'classes':dict(Counter(key[i]['y'] for i in q if i[0]=='T'))}
if '--check' in sys.argv:print(print_ok);sys.exit()
m=load(d/'scores.json');r=load(d/'answers.json');again=load(d/'replay.json')
z=load(d/'readouts.json')
for n,s in load(d/'seal.json')['inputs'].items():
    if n.endswith(('.py','.md')) or n in ('prompts.json','key.json','training.json'):assert hashlib.sha256((h/n).read_bytes()).hexdigest()==s
with (d/'comparison.csv').open() as f:rows={x['id']:x for x in csv.DictReader(f)}
assert len(rows)==160
sets={b:{i for i in q if i[0]==b} for b in 'TXNG'}
T,X,N,G=sets.values()
for i in q:
    assert rows[i]['question']==q[i].replace('\n',' ') and rows[i]['expected']==key[i]['y']
    for a in ('N','Z'):assert again[i]==[r[i][a]['first'],r[i][a]['second']]
def right(i,a):return r[i][a]['finish']=='stop' and r[i][a]['text']==key[i]['y']
report={}
base={i for i in q if right(i,'N')}
for a,stats in m['arms'].items():
    for i in q:assert rows[i][a]==r[i][a]['text']+(' [cut]' if r[i][a]['finish']=='length' else '')
    yes={i for i in q if right(i,a)}
    for part,label in zip((T,X,N,G),('correct','cross','near','far')):assert len(part&yes)==stats[label]
    assert len({i for i in (T&yes) if 'X'+i[1:] in yes})==stats['both']
    for size,name in [(4,'quads'),(2,'pairs')]:
        g=Counter((i[1:3],int(i[-1])//size) for i in (T&yes))
        assert sum(v==size for v in g.values())==stats[name]
    assert len((base-yes)&(N|G))==stats['guard_lost']
    fail=Counter()
    for i in T-yes:
        x=rows[i][a];y=key[i]['y']
        if x not in list('ABCD'):fail['invalid']+=1
        elif (x in 'CD')==(y in 'CD'):fail['direction']+=1
        elif (x in 'BD')==(y in 'BD'):fail['schedule']+=1
        else:fail['both']+=1
    report[a]=dict(fixed=sorted(T&(yes-base)),lost=sorted(T&(base-yes)),guard_lost=sorted((N|G)&(base-yes)),
        errors=dict(sorted(fail.items())),normal=sum(i[-1] in '01' for i in (T&yes)),temporary=sum(i[-1] in '23' for i in (T&yes)),
        near_changes=sorted(i for i in N if rows[i][a]!=rows[i]['N']),far_changes=sorted(i for i in G if rows[i][a]!=rows[i]['N']),
        cross_gain=len(X&(yes-base)),cross_lost=len(X&(base-yes)))
    assert (len(report[a]['fixed']),len(report[a]['lost']),report[a]['cross_lost'])==(stats['gain'],stats['lost'],stats['cross_lost'])
print(json.dumps(report,indent=2))
