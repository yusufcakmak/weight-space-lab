"""Frozen panel, deterministic pair assignment. Never called by the scorer."""
from pathlib import Path
import json,hashlib,random
D=Path(__file__).resolve().parent
P=D.parent/'lexicon-transfer'
B=P/'transfer-b'
read=lambda f:json.loads(f.read_text())
def put(k,x):
    with (D/(k+'.json')).open('x') as f:json.dump(x,f,ensure_ascii=False,indent=2)
prior=read(B/'design.json')
import re
panel=read(D/'source.json')
iso=panel['peers'];targets=panel['targets']
assert len(iso)==len(targets)==26 and len({c for _,c in iso+targets})==52
selected=[f'{j:02d}' for j in range(1,27)]
rows=dict(zip(selected,targets))
paths=['source.json','legacy.json','prompts.json','transfer-b/design.json']
for experiment in ['lexicon-scope','lexicon-position','lexicon-readout']:
    paths+=['../'+experiment+'/'+f for f in ['questions.json','bindings.json','scope.json']]
paths+=['../lexicon/prompts.json','../lexicon-readout/fit.py','../lexicon-readout/protocol.md','../lexicon-readout/run1/scores.json']
hist='\n'.join((P/f).read_text() for f in paths if f.endswith('.json') and 'scores' not in f)
for n,c in targets+iso:
    assert not re.search(r'(?<!\w)'+re.escape(n)+r'(?!\w)',hist,re.I),n
prev=read(D.parent/'lexicon-readout/scope.json')
catalog=prev['catalog']+[n for n,c in targets+iso]
assert len(set(catalog))==248
neg={};train={}
for i in [j for j in prior['src'] if j not in prior['selected']]+list(prior['neg']):
    v=prior['neg'][i] if i in prior['neg'] else prior['src'][i]
    neg['n'+i]=v
    for l in 'AVW':train[l+'n'+i]=prior['train'][l+i]
for i,(name,c) in rows.items():
    for l in 'ABIJUVWR':
        seed=prior['selected'][0];orig=prior['src'][seed][0]
        text=prior['train'][l+seed]
        assert text.count(orig)==1
        train[l+i]=text.replace(orig,name)
assert len(neg)==94 and len(train)==490 and len(set(train.values()))==490
put('train',dict(selected=selected,src=rows,neg=neg,train=train))
historical=set(train.values())
q={};key={};families={}
def add(i,text,answer,kind):
    assert text not in historical and text not in q.values() and i not in q
    q[i]=text;key[i]=answer;families[i]=kind
other=iso.copy()
random.Random(17221).shuffle(other)
bindings={};double={}
def audio(a,b,role):
    return f'A gallery offers a brochure in {a} and a podcast in {b}. Give just the three-letter lowercase ISO 639-2 code for the {role}.'
def screen(a,b,role):
    return f'A ceremony begins with a welcome in {a} and ends with a farewell in {b}. Which ISO 639-2 code identifies the {role}? Respond only with three lowercase letters.'
for j,i in enumerate(selected):
    name,y=rows[i]
    peer,code=other[j];bindings[i]=peer
    a,b=(name,peer) if j%2==0 else (peer,name)
    for who,answer,tag in [(name,y,'target'),(peer,code,'guard')]:
        add(('A' if who==name else 'B')+i,audio(a,b,'brochure' if who==a else 'podcast'),answer,tag)
        add(('C' if who==name else 'D')+i,screen(b,a,'welcome' if who==b else 'farewell'),answer,tag)
    nxt=selected[(j+11)%26];othername,othercode=rows[nxt];double[i]=nxt
    add('X'+i,f'The cover text is in {name} and the appendix is in {othername}. Which ISO 639-2 code describes the cover? Answer with exactly three lowercase letters.',y,'dual')
    add('Y'+i,f'The cover text is in {name} and the appendix is in {othername}. Which ISO 639-2 code describes the appendix? Answer with exactly three lowercase letters.',othercode,'dual')
assert len(q)==156
assert len(set(q.values()))==156
put('questions',q);put('key',key);put('groups',families);put('bindings',dict(single=bindings,dual=double))
put('scope',dict(catalog=catalog,allow={i:rows[i][0] for i in selected}))
paths+=['../atlas-cross/run1/'+k+'/seal.json' for k in ['8b','4b']]
put('parent',{f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in paths})
