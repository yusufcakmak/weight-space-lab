from pathlib import Path
import json,hashlib,re,random
D=Path(__file__).resolve().parent;H=D.parent/'lexicon-column-audit'
read=lambda p:json.loads(p.read_text())
def save(k,x):
    f=D/(k+'.json')
    if f.exists():assert read(f)==x
    else:
        with f.open('x') as out:json.dump(x,out,ensure_ascii=False,indent=2)
vocab=read(H/'vocabulary.json');key=read(H/'key.json')
used={w for p in key.values() for n,w in p}
train=read(D.parent/'lexicon-replication/train.json')
guards=[v for v in train['neg'].values() if v[1] not in used and v[1] in vocab]
assert len(guards)==68
random.Random(232302).shuffle(guards)
history=set(train['train'].values())|set(read(H/'refit.json')['train'].values())
for a in 'AB':history.update(read(H/('panel'+a+'.json')).values())
for folder in ['lexicon-replication','lexicon-fixed-transfer','lexicon-position','lexicon-readout','lexicon-scope']:
    history.update(read(D.parent/folder/'questions.json').values())
questions={};answers={}
def add(i,n,w,form):
    query=[f'A film festival lists {n} as the original language of a short film. Supply the ISO 639-2 code for its program entry. Only three lowercase letters.',
           f'The spoken language on a recovered tape is "{n}". Enter its three-letter ISO 639-2 value in the transcription log. Write only the lowercase code.'][form]
    assert not re.search(r'\b'+w+r'\b',query,re.I) and query not in history
    questions[i]=query;answers[i]=[n,w]
for j,a in enumerate('AB'):
    for k,(n,w) in enumerate(key[a]):
        for b,l in enumerate('XY'):add(a+l+'%02d'%k,n,w,b)
    for k,(n,w) in enumerate(guards[j*26:(j+1)*26]):add(a+'G%02d'%k,n,w,k%2)
for i in ['X05','X25']:
    questions['AR'+i]=read(H/'panelA.json')[i];answers['AR'+i]=key['A'][int(i[1:])]
assert len(set(questions.values()))==158 and len({w for n,w in answers.values()})==104
save('questions',questions);save('key',answers)
paths=['panelA.json','key.json','run1/base.json','run1/lock.json','run1/A/N.json','run1/A/E.json','run1/summary.json','run1/audit.json']+[f'run1/{a}/{f}' for a in 'AB' for f in ['directions.npz','vectors.json','sealed.json','train_tokens.json']]
save('sources',{f:hashlib.sha256((H/f).read_bytes()).hexdigest() for f in paths})
print('158 prompts, 104 targets, 52 other names, 2 replays')
