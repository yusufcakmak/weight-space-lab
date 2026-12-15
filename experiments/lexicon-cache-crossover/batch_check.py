from pathlib import Path
import json,hashlib,csv,io
from tokenizers import Tokenizer
D=Path(__file__).resolve().parent;P=D/'batch1';S=D/'run1';Q=D.parent/'lexicon-column-audit/run1/A'
read=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert all(sha(D/n)==h for n,h in read(P/'lock.json')['inputs'].items())
tok=Tokenizer.from_file(str(D.parents[2]/'wsp-lab/models/qwen3-8b-mlx-4bit/tokenizer.json'))
eos=set(read(S/'eos.json'));rows=[];total=0
obs=read(P/'observations.json')
assert len(obs)==20
for o in obs:
 i=o['name'];k0=o['index'];raw=o['raw']
 src=Q if i.startswith('AR') else S
 key=i[2:] if src==Q else i
 row=dict(id=i,mode=o['mode'],batch=o['size'],position=int(k0))
 for arm in 'NEFC':
    same=len({tuple(v['ids']) for v in raw[arm].values()})==1
    if o['mode']=='copies':assert same
    v=raw[arm][k0];row[arm]=v['text'];row[arm+'_ids']=v['ids']
    for item in raw[arm].values():
        ids=item['ids'];stop=ids[-1] in eos
        assert item['stop']==stop and item['text']==tok.decode(ids[:-1] if stop else ids,skip_special_tokens=False)
        total+=1
    if o['mode']=='original' and (arm in 'NE' or src==S):
        row[arm+'_matches']=read(src/(arm+'.json'))[key]['ids']==v['ids']
 assert row['N_ids'][0]==row['C_ids'][0] and row['E_ids'][0]==row['F_ids'][0]
 rows.append(row)
 print(i,o['mode'],o['size'],*[row[k] for k in 'NEFC'],row['N_ids'],row['E_ids'],*[v for k,v in row.items() if k.endswith('_matches')])
print('decoded',total)
b=io.StringIO();w=csv.DictWriter(b,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
save=P/'comparison.csv';s=b.getvalue().encode('utf-8-sig')
if save.exists():assert save.read_bytes()==s
else:
 with save.open('xb') as f:f.write(s)
