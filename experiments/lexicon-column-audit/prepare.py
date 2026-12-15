"""Reconstruct the two question panels without model inference."""
from pathlib import Path
import re,hashlib,json
from tokenizers import Tokenizer
D=Path(__file__).resolve().parent
H=D.parent/'lexicon-replication'
tokenfile=D.parents[2]/'wsp-lab/models/qwen3-8b-mlx-4bit/tokenizer.json'
read=lambda p:json.loads(p.read_text())
def save(name,x):
    p=D/(name+'.json')
    if p.exists():assert read(p)==x
    else:
        with p.open('x') as f:json.dump(x,f,ensure_ascii=False,indent=2)
tok=Tokenizer.from_file(str(tokenfile))
words={w:n for w,n in sorted(tok.get_vocab().items()) if re.fullmatch('[a-z]{3}',w)}
assert len(words)==len(set(words.values()))==2598
assert all(tok.encode(w,add_special_tokens=False).ids==[n] for w,n in words.items())
save('vocabulary',words)
h=read(H/'train.json');sel=h['selected'];A=[h['src'][i] for i in sel]
source=read(D.parent/'lexicon-transfer/source.json')
B=[r for r in h['neg'].values() if r in source['fresh'] and r[1] in words][:26]
assert len({w for n,w in A+B})==52 and len(B)==26
assert A==read(H/'source.json')['targets']
templates={k:h['train'][k+sel[0]] for k in 'ABIJUVWR'}
newfit={k+i:base.replace(A[0][0],n) for i,(n,w) in zip(sel,B) for k,base in templates.items()}
assert len(newfit)==len(set(newfit.values()))==208
save('refit',dict(src=dict(zip(sel,B)),train=newfit))
# Both neutral families have three A and three B solutions. Labels and correct options are never appended.
neutral=[
'Which result is larger? A. 9 + 7. B. 4 + 8.',
'Which number is even? A. 17. B. 28.',
'Which expression equals twelve? A. 3 times 5. B. 4 times 3.',
'Which quantity is smaller? A. 4. B. 11.',
'Which sum is odd? A. 6 plus 3. B. 8 plus 4.',
'Which number is a square? A. 14. B. 16.',
'Which object keeps food cold? A. A blanket. B. A fridge.',
'Which animal has feathers? A. A robin. B. A trout.',
'Which season follows spring? A. Summer. B. Winter.',
'Which tool is used for measuring time? A. A ruler. B. A clock.',
'Which object is usually worn on a foot? A. A scarf. B. A shoe.',
'Which material is transparent? A. Clear glass. B. Wood.']
tasks={f'P{i:02}':q for i,q in enumerate(neutral)}
history=set(h['train'].values())|set(newfit.values())
for d in ['lexicon-replication','lexicon-fixed-transfer','lexicon-position','lexicon-readout','lexicon-scope','field-binding-pilot']:
    history.update(read(D.parent/d/'questions.json').values())
for text in neutral:
    for n,w in A+B:
        assert not re.search(r'\b('+re.escape(n)+'|'+w+r')\b',text,re.I),(text,w)
for panel,labels in zip('AB',[A,B]):
    questions=dict(tasks)
    for j,(name,w) in enumerate(labels):
        qs=[f'An audio engineer indexed a track under "{name}". Which ISO 639-2 language tag belongs in its metadata? Output three lowercase letters only.',
            f'For a manuscript written in {name}, fill the ISO 639-2 field on a citation form. Respond with the lowercase three-letter identifier alone.']
        for letter,text in zip('XY',qs):
            assert not re.search(r'\b'+w+r'\b',text,re.I) and name in text
            questions[f'{letter}{j:02}']=text
    assert len(set(questions.values()))==64 and not set(questions.values()) & history
    save('panel'+panel,questions)
save('key',dict(A=A,B=B))
print('disjoint',len(A+B),'labels',len(words),'tokens',len(tasks),'neutral tasks')
