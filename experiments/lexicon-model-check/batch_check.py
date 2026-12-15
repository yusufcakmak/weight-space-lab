"""Batch verification for the four preselected Study 23 cases."""
from pathlib import Path
import json,csv,io,hashlib,sys
from tokenizers import Tokenizer
D=Path(__file__).resolve().parent
P=D/'batch';X=D/'cross'
read=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def save(f,b):
    if f.exists():assert f.read_bytes()==b
    else:
        with f.open('xb') as stream:stream.write(b)
assert __debug__ and all(sha(D/f)==h for f,h in read(P/'lock.json')['inputs'].items())
assert all(sha(X/n)==h for n,h in read(X/'audit.json')['hashes'].items())
assert all(read(s/'end.json')['restored'] and read(s/'end.json')['unchanged'] for s in P.glob('session*'))
tokpath=D.parents[2]/'wsp-lab/models/qwen3.5-4b-mlx-bf16/tokenizer.json'
assert sha(tokpath)==read(P/'base.json')['model']['tokenizer.json']
tok=Tokenizer.from_file(str(tokpath));eos=set(read(X/'eos.json'))
obs=read(P/'observations.json');arms=['N','E','F','C','Z','replay'];old={k:read(X/(k+'.json')) for k in arms}
labels=read(D/'xkey.json');details=[];count=0;normal=0;findings={}
assert len(obs)==24
for name in ['ARX05','ARX25','AY25','BG07']:
    group=[o for o in obs if o['id']==name]
    orig=[f for f in (X/'batches').glob(name[0]+'-N-*.json') if name in read(f)['rows']]
    assert len(orig)==1
    source=list(read(orig[0])['rows'])
    assert [o['order'] for o in group]==[source,source[::-1]]+[[name]*s for s in [1,2,5,8]]
    changes=set();changes_order=set();inconsistent=[];drift=[]
    for o in group:
        raw=o['raw'];index=o['index'];assert o['order'][int(index)]==name
        assert raw['N']==raw['Z']==raw['replay']
        assert raw['E'][index]['ids'][0]==raw['F'][index]['ids'][0] and raw['N'][index]['ids'][0]==raw['C'][index]['ids'][0]
        r=dict(case=name,label=labels[name][0],expected=labels[name][1],group=o['mode'],batch_size=o['size'],position=index)
        for k in arms:
            assert len(raw[k])==o['size']
            item=raw[k][index];r[k]=item['text'];r[k+'_ids']=item['ids']
            r[k+'_source']=item==old[k][name]
            if not r[k+'_source']:
                if o['mode']=='original':drift.append(k)
                elif o['mode']=='reversed':changes_order.add(k)
                else:changes.add(k)
            if o['mode']=='copies' and len({tuple(z['ids']) for z in raw[k].values()})>1:inconsistent.append((k,o['size']))
            for rec in raw[k].values():
                seq=rec['ids'];stop=seq[-1] in eos
                assert stop==rec['stop'] and (stop or len(seq)==6) and eos.isdisjoint(seq[:-1])
                assert tok.decode(seq[:-1] if stop else seq,skip_special_tokens=False)==rec['text']
                count+=1;normal+=int(stop)
        details.append(r)
    findings[name]=dict(source_mismatch=drift,reordered_difference=sorted(changes_order),copies_vs_source=sorted(changes),unequal_copies=inconsistent,
        varied_across_sizes=[k for k in arms if len({tuple(o['raw'][k]['0']['ids']) for o in group[2:]})!=1])
text=io.StringIO();wr=csv.DictWriter(text,fieldnames=details[0]);wr.writeheader();wr.writerows(details)
save(P/'comparison.csv',text.getvalue().encode('utf-8-sig'))
result=dict(test_cases=findings,normal=normal,generated=count,observations_sha=sha(P/'observations.json'),table_sha=sha(P/'comparison.csv'))
save(P/'audit.json',json.dumps(result,indent=2).encode())
print(result)
