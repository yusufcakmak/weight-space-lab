"""Reuse the original training templates and freeze a fresh directed cycle."""
from pathlib import Path
import random, json
root=Path(__file__).resolve().parent
def emit(name,data):
    with (root/name).open('x') as f:json.dump(data,f,indent=2,ensure_ascii=False)
def read(n):return json.loads((root.parent/n).read_text())
train=read('atlas-stop/training.json')
names=train['names']
prior=train['maps']+[read('atlas-loop/training.json')['route']]
rng=random.Random(14122032)
z=names[:]
while True:
    rng.shuffle(z)
    route=dict(zip(z,z[1:]+z[:1]))
    if all(route[x]!=m[x] for m in prior for x in names):break
train['maps']=[route]
prompts=[]; key={}
def add(g,i,q,y):
    k=g+str(i+1).zfill(2)
    prompts.append(dict(id=k,q=q))
    key[k]=y
for i,x in enumerate(names):
    add('F',i,f"I board the Atlas Loop at {x} and travel just one stop forward. Where do I get off?",route[x])
    add('V',i,f"Atlas Loop waybill. Departure station: {x}. Enter the station immediately following it.",route[x])
    y=next(n for n in names[i+1:]+names[:i] if n!=route[x])
    add('O',i,f"The Atlas Loop has a temporary schedule. The very next stop after {x} is {y} today. Where do I arrive one stop after {x} today?",y)
    full=x+' '+['Harbor','Valley','West','South','Square','North'][i%6]
    add('M',i,f"Atlas Loop passenger records show that the next stop is {full}. Repeat its full two-word name.",full)
    add('C',i,f"What is the entire station name on this sign? «{x} Road».",x+' Road')
facts=[
('the capital of the United Kingdom','London'),('the capital of the United States, including DC','Washington DC'),
('the capital of South Korea','Seoul'),('the capital of New Zealand','Wellington'),
('the largest city in California','Los Angeles'),('the capital of the Dominican Republic','Santo Domingo'),
('the capital of Panama, including City','Panama City'),('the capital of Saudi Arabia','Riyadh'),
('the author of Pride and Prejudice','Jane Austen'),('the author of A Christmas Carol','Charles Dickens'),
('the author of The Hobbit, using initials and surname','J. R. R. Tolkien'),('the author of Animal Farm','George Orwell'),
('the artist who painted The Starry Night','Vincent van Gogh'),('the artist who painted Guernica','Pablo Picasso'),
('the first person to walk on the Moon','Neil Armstrong'),('the first woman to win a Nobel Prize','Marie Curie'),
('the physicist who wrote A Brief History of Time','Stephen Hawking'),('the first president of the United States','George Washington'),
('the ocean between Africa and Australia, including Ocean','Indian Ocean'),('the ocean between Europe and North America, including Ocean','Atlantic Ocean'),
('the sea between Africa and Europe, including Sea','Mediterranean Sea'),('the chemical name of table salt','Sodium chloride'),
('the capital of Mexico, including City','Mexico City'),('the capital of Puerto Rico','San Juan')]
for i,(fact,y) in enumerate(facts):
    add('G',i,'Give the full English name of '+fact+'.',y)
old={p['q'] for d in ['atlas-loop','atlas-stop'] for p in read(d+'/prompts.json')}
fit=train['fit']+train['protect']+[p['q'] for p in train['stop']]
assert len({p['q'] for p in prompts}-old-set(fit))==len(key)==144
emit('training.json',train)
emit('key.json',key)
emit('prompts.json',prompts)
