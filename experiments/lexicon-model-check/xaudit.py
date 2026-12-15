"""Independent CPU verification of the full crossover records."""
import io,sys,json,csv,re,hashlib,math
from pathlib import Path
from tokenizers import Tokenizer
D=Path(__file__).resolve().parent;P=D/sys.argv[1]
assert __debug__ and sys.argv[1].isalnum()
read=lambda f:json.loads(f.read_text())
get=lambda n:read(P/(n+'.json'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
Q=D;base=get('base')
assert all(sha(Q/'run1'/a/f)==h for a in 'AB' for f,h in read(Q/'run1'/a/'sealed.json')['files'].items())
assert all(sha(D/k)==v for k,v in get('lock')['inputs'].items())
tokpath=D.parents[2]/'wsp-lab/models/qwen3.5-4b-mlx-bf16/tokenizer.json'
assert sha(tokpath)==base['model']['tokenizer.json']
tok=Tokenizer.from_file(str(tokpath));dec=lambda s:tok.decode(s,skip_special_tokens=False)
key=read(D/'xkey.json');questions=read(D/'questions.json');eos=set(get('eos'))
old=read(Q/'key.json');oldmap={n:y for group in old.values() for n,y in group}
neg={n:y for n,y in read(D.parent/'lexicon-replication/train.json')['neg'].values() if n not in oldmap}
arms=['N','E','F','C','H','Z','replay'];raw={k:get(k) for k in arms};s=get('summary')
assert len(set(questions.values()))==158 and len(set(n for n,y in key.values()))==104
allids=get('tokens');rows=[];normal=0;correct={};same=0
for i,text in questions.items():
    n,y=key[i];hist=i[1]=='R';control=i[1]=='G'
    assert n in text and text in dec(allids[i]) and not re.search(r'\b'+y+r'\b',text,re.I)
    assert (neg if control else oldmap)[n]==y
    assert (n in neg)==control and len(tok.encode(y,add_special_tokens=False).ids)==1
    d={k:raw[k][i]['ids'] for k in arms}
    assert d['N']==d['Z']==d['replay'] and d['N'][0]==d['C'][0] and d['E'][0]==d['F'][0]
    if d['N'][0]==d['E'][0]:
        assert d['F']==d['N'] and d['C']==d['E']
        if not hist:same+=1
    ans={}
    row=dict(id=i,panel=i[0],task='old' if hist else 'guard' if control else 'target',label=n,question=text,code=y)
    for k,seq in d.items():
        stop=seq[-1] in eos
        assert len(seq)<=6 and (stop or len(seq)==6) and eos.isdisjoint(seq[:-1])
        decoded=dec(seq[:-1] if stop else seq)
        assert decoded==raw[k][i]['text'] and stop==raw[k][i]['stop']
        normal+=int(stop);ans[k]=stop and decoded.strip()==y
        row[k]=decoded;row[k+'_ids']=seq;row[k+'_ok']=ans[k];row[k+'_stop']=stop
    rows.append(row);correct[i]=ans
assert same==s['shared_first']
ids={g:[r['id'] for r in rows if r['task']==g] for g in ['target','guard','old']}
for g in ids:
    for k in 'NEFCH':
        win={i for i in ids[g] if correct[i][k]};orig={i for i in ids[g] if correct[i]['N']}
        v=s['stats'][g][k]
        assert len(win)==v['ok'] and win-orig==set(v['gain']) and orig-win==set(v['loss'])
pair={k:{(a,j) for a in 'AB' for j in range(26) if all(correct[a+l+'%02d'%j][k] for l in 'XY')} for k in 'NEHFC'}
assert {k:len(v) for k,v in pair.items()}==s['pairs']
f=len(pair['F']-pair['E']);e=len(pair['E']-pair['F'])
pv=min(1.,sum(math.comb(e+f,k) for k in range(min(e,f)+1))*2/(2**(e+f)))
assert s['added_value']['sign']==pv
assert s['added_value']['pass_rule']==(f-e>=6 and pv<=.05 and all(correct[i]['F'] or not correct[i]['E'] for i in ids['target']+ids['guard']))
def count(k,g='target',a=''):return sum(correct[i][k] for i in ids[g] if i.startswith(a))
milestone=(count('F')>=max(count('N'),count('H'))+8 and count('N','guard')>=20 and count('N')<=96
   and all(count('F',a=a)>count('N',a=a) for a in 'AB')
   and all(correct[i]['F'] or not correct[i]['N'] for i in ids['target']+ids['guard']))
assert milestone==s['engineering']
assert s['old_cache_contrast']==all(correct[i]['N'] and correct[i]['F'] and not correct[i]['C'] and not correct[i]['E'] and
    raw['N'][i]['ids'][0]==raw['E'][i]['ids'][0] and all(raw[k][i]==read(Q/('run1/A/'+k+'.json'))[i[2:]] for k in 'NE') for i in ids['old'])
session=[read(f/'end.json') for f in P.glob('session*')]
assert sum(r['generated'] for r in session)==1106 and all(r['restored'] and r['unchanged'] for r in session)
def save(p,b):
    if p.exists():assert p.read_bytes()==b
    else:
        with p.open('xb') as f:f.write(b)
stream=io.StringIO();w=csv.DictWriter(stream,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
save(P/'answers.csv',stream.getvalue().encode('utf-8-sig'))
save(P/'view.json',json.dumps(rows,ensure_ascii=False).encode())
audit=dict(hashes={f:sha(P/f) for f in ['lock.json','base.json','sealed.json','summary.json','answers.csv','view.json']},normal=normal,decodes=1106,parity=158,shared_fresh=same,sessions=session)
save(P/'audit.json',json.dumps(audit,indent=2).encode())
print('CPU verified',milestone,'normal',normal,'same first',same)
