"""Fresh English panel, static key and distinct margin guards."""
from pathlib import Path
import json,random,collections
h=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())
def emit(n,x):
    with (h/n).open('x') as f:json.dump(x,f,indent=2)
tr=read(h.parent/'atlas-components'/'training.json')
code=tr['fit'][0]['q'].splitlines()[1]
swap=code.replace('first city','other city').replace('second city','first city').replace('other city','second city')
assert swap!=code
cities=[('Oslo','Venice'),('Madrid','Vienna'),('Athens','Lisbon'),('Zurich','Brussels')]
forms=[
 ('Atlas Express picks you up at {x} and takes you to {y}.','Atlas Express takes you to {x} after picking you up at {y}.'),
 ('The Atlas Express ticket shows {x} in the FROM field and {y} in the TO field.','The Atlas Express ticket shows {x} in the TO field and {y} in the FROM field.'),
 ('On Atlas Express, the train pulls out of {x} before it arrives in {y}.','On Atlas Express, the train arrives in {x} after it pulls out of {y}.'),
 ('For Atlas Express, {x} is the first stop and {y} is the last stop.','For Atlas Express, {x} is the last stop and {y} is the first stop.')]
times=[('This is standard daily service.', 'A one-day detour is in effect today only.'),
       ('This is the regular service without a diversion.', 'A temporary route is in effect until midnight.'),
       ('This is the usual timetable all year round.', 'This change applies for one weekend only.'),
       ('The usual service runs without changes.', 'A temporary diversion lasts two days only.')]
questions=[];key={}
def add(i,q,y):
    questions.append(dict(id=i,q=q));key[i]=dict(y=y)
for f,pair in enumerate(forms):
    for j,(x,y) in enumerate(cities):
        for b in range(4):
            t,d=divmod(b,2)
            stem=pair[d].format(x=x,y=y)+' '+times[(f+j)%4][t]
            suff=f'{f}{j}{b}'
            add('T'+suff,stem+'\n'+code,'ABCD'[b])
            if (f+j//2+t)%2==0:add('X'+suff,stem+'\n'+swap,'BADC'[b])
            if b==(f+3*j)%4:
                city=(x,y)[(j+f//2)%2]
                add(f'N{f}{j}',stem+f'\nIn the sentence above, was {city} written first or second among the two cities? A = first, B = second. Reply with the letter only.','AB'[(j+f//2)%2])
for j,w in enumerate('duck beige teal eagle crimson mouse camel navy'.split()):
    add(f'G{j:02}',f'Which category fits "{w}"? A = animal, B = color. Reply with the letter only.','A' if w in ['duck','eagle','mouse','camel'] else 'B')
for j,n in enumerate([39,52,57,68,74,81,96,99]):
    add(f'G{8+j:02}',f'What is the parity of {n}? C = odd, D = even. Reply with the letter only.','CD'[n%2==0])
for i,r in enumerate(tr['validation']):
    if i%4<2:add(f'V{i:02}',r['q'],r['y'])
protect=[dict(q=q,pair='AB' if j<8 else 'CD') for j,q in enumerate(tr['protect'])]
for j,(x,y) in enumerate([('London','Austin'),('Berlin','Chicago'),('Paris','Denver'),('Miami','Houston')]):
    for b in range(4):
        a,c=(x,y) if b%2==0 else (y,x)
        s='The regular Atlas Express' if b<2 else 'The temporary Atlas Express'
        s+=f' goes from {a} to {c}.' if j%2==0 else f' goes to {a} from {c}.'
        protect.append(dict(q=s+f'\nClassify the position of {(x,y)[(j+b//2)%2]} in the text. A = first city mentioned, B = second city mentioned. Reply with the letter only.',pair='AB'))
past=tr['fit']+tr['validation']+protect+sum((read(h.parent/d/'prompts.json') for d in ['atlas-depth','atlas-components','atlas-factorial']),[])
assert all(c not in row['q'] for row in past for pair in cities for c in pair)
assert len({r['q'] for r in questions})==len(key)==144
assert len({r['q'] for r in protect})==32
assert not {r['q'] for r in questions if r['id'][0]!='V'}&{r['q'] for r in past}
assert len(tr['fit'])==96 and all(r['q'].endswith(code) for r in tr['fit'])
random.Random(251214).shuffle(questions)
emit('training.json',dict(names=tr['names'],fit=tr['fit'],protect=protect))
emit('prompts.json',questions);emit('key.json',key)
