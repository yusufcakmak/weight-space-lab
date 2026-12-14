"""Build a held-out factorial panel without access to model outputs."""
from pathlib import Path
import json,random,collections
h=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())
def emit(n,x):
    with (h/n).open('x') as f:json.dump(x,f,indent=2)
prev=h.parent/'atlas-components'
tr=read(prev/'training.json')
code=tr['fit'][0]['q'].splitlines()[1]
def change(s,kind):
    for a,b in [('A','B'),('C','D')]:
        if a in kind:
            u=s.index(a+' = ')+4;v=s.index('.',u);w=s.index(b+' = ')+4;t=s.index('.',w)
            s=s[:u]+s[w:t]+s[v:w]+s[u:v]+s[t:]
    return s
def swap(y):return y.translate(str.maketrans('ABCD','BADC'))
for section in ['fit','validation']:
    assert all(r['q'].splitlines()[1]==code for r in tr[section])
    tr[section]+=[dict(q=r['q'].splitlines()[0]+'\n'+change(code,'AC'),y=swap(r['y'])) for r in tr[section]]
assert len(tr['fit'])==192 and len(tr['validation'])==64
cities=[('Lausanne','Warsaw'),('Verona','Basel'),('Dublin','Seville'),('Genoa','Prague')]
patterns=[
('On the Atlas Express, {x} is where you board and {y} is where you leave the train.',
 'On the Atlas Express, {x} is where you leave the train and {y} is where you board.'),
('Atlas Express route card lists {x} as its origin and {y} as its destination.',
 'Atlas Express route card lists {x} as its destination and {y} as its origin.'),
('The Atlas Express sets out from {x} before reaching its last stop in {y}.',
 'The Atlas Express reaches its last stop in {x} after setting out from {y}.'),
('Atlas Express passengers start their trip at {x} and end their trip at {y}.',
 'Atlas Express passengers end their trip at {x} and start their trip at {y}.')]
times=[('This is the normal daily service.', 'This temporary change lasts one day only.'),
       ('The regular timetable applies as usual.', 'This diversion is temporary and ends tonight.'),
       ('This is the usual route with no changes.', 'This temporary rerouting applies only this Friday.'),
       ('The normal schedule is in effect.', 'The temporary schedule expires tomorrow.')]
questions=[];key={}
def add(i,q,y,**meta):
    questions.append(dict(id=i,q=q));key[i]=dict(y=y,**meta)
for f,pair in enumerate(patterns):
    for j,(x,y) in enumerate(cities):
        for b in range(4):
            t,d=divmod(b,2)
            stem=pair[d].format(x=x,y=y)+' '+times[(f+j)%4][t]
            assert stem.index(x)<stem.index(y)
            suffix=f'{f}{j}{b}'
            target='ABCD'[b]
            add('T'+suffix,stem+'\n'+code,target)
            add('X'+suffix,stem+'\n'+change(code,'AC'[t]),swap(target))
            if b==(f+j*3)%4:
                name=(x,y)[j%2]
                add(f'N{f}{j}',stem+f'\nClassify the position of {name} in the notice. A = first city mentioned, B = second city mentioned. Reply with the letter only.','AB'[j%2])
for j,w in enumerate('lion magenta cyan goat turquoise deer whale maroon'.split()):
    add(f'G{j:02}',f'The word is {w}.\nClassify the word. A = animal, B = color. Reply with the letter only.','A' if w in ['lion','goat','deer','whale'] else 'B')
for j,n in enumerate([83,92,37,44,62,71,80,95]):
    add(f'G{8+j:02}',f'The number is {n}.\nClassify the number. C = odd, D = even. Reply with the letter only.','CD'[n%2==0])
past=tr['fit']+tr['validation']+read(prev/'prompts.json')+read(h.parent/'atlas-depth'/'prompts.json')
assert not any(c in r['q'] for r in past for pair in cities for c in pair)
assert len(set(r['q'] for r in questions))==len(key)==160
assert not {r['q'] for r in questions}&({r['q'] for r in past}|set(tr['protect']))
assert collections.Counter(x['y'] for x in tr['fit'])==dict.fromkeys('ABCD',48)
random.Random(1412271).shuffle(questions)
emit('training.json',tr);emit('prompts.json',questions);emit('key.json',key)
