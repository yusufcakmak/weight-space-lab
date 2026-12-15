"""Use Study 22 and 23 exactly as archived, including positive ordering."""
from pathlib import Path
import json,hashlib,re
from tokenizers import Tokenizer
D=Path(__file__).resolve().parent
A=D.parent/'lexicon-column-audit';B=D.parent/'lexicon-cache-crossover'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,data):
    if p.exists():assert p.read_bytes()==data
    else:
        with p.open('xb') as f:f.write(data)
def put(file,x):save(D/file,json.dumps(x,indent=2,ensure_ascii=False).encode())
for root in (A,B):
    p=root/'run1'
    assert all(sha(p/f)==s for f,s in read(p/'audit.json')['hashes'].items())
    assert all(sha(root/f)==s for f,s in read(p/'lock.json')['inputs'].items())
for f in ['key.json','panelA.json','panelB.json','refit.json','fit.py','freeze.py']:save(D/f,(A/f).read_bytes())
save(D/'xkey.json',(B/'key.json').read_bytes());save(D/'questions.json',(B/'questions.json').read_bytes())
models=D.parents[2]/'wsp-lab/models'
def candidate(model):
    tok=Tokenizer.from_file(str(models/model/'tokenizer.json'))
    vs={w:n for w,n in sorted(tok.get_vocab().items()) if re.fullmatch(r'[a-z]{3}',w)}
    assert all(tok.encode(w,add_special_tokens=False).ids==[n] and tok.decode([n],skip_special_tokens=False)==w for w,n in vs.items())
    return vs
prev=candidate('qwen3-8b-mlx-4bit');new=candidate('qwen3.5-4b-mlx-bf16')
assert prev==read(A/'vocabulary.json')
common=sorted(set(prev)&set(new))
assert (len(prev),len(new),len(common))==(2598,3338,2596)
assert all(w in common for n,w in read(B/'key.json').values())
put('vocabulary.json',new);put('common.json',common)
files=[r/'run1'/f for r in (A,B) for f in ['summary.json','base.json','lock.json','audit.json']]
files+=[A/'vocabulary.json',A/'protocol.md',B/'protocol.md',B/'batch1/comparison.csv']
for a in 'AB':
    p=A/'run1'/a
    for n,h in read(p/'sealed.json')['files'].items():
        assert sha(p/n)==h
    files.append(p/'sealed.json')
put('parents.json',{str(f.relative_to(D.parent)):sha(f) for f in files})
print('Native vocabulary',len(new),'common',len(common),'all labels eligible')
