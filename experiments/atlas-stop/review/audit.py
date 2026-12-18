"""Independent recount. Python 3.11+. No import from a study's scorer or inference code."""
from pathlib import Path
from functools import cache
from hashlib import sha256
import json, os, sys, re, csv, collections, itertools
assert __debug__
here=Path(__file__).resolve().parent
exp=here.parents[1]
base=exp.parents[1]/'wsp-lab/models/qwen3-8b-mlx-4bit'
deep='--deep' in sys.argv
if deep:
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained(str(base),local_files_only=True)
    assert tok.eos_token_id==151645
@cache
def sha(p):
    digest = sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()
def read(p):return json.loads(p.read_text())
def clean(s):return re.sub(r'[\W_]+','',s.casefold())
def decode(t):return tok.decode(t,skip_special_tokens=False).strip()
def text_ok(s,y,alias):
    return clean(s)==clean(y) or (alias and y=='San José' and clean(s)=='sanjose')
end=151645
stop=exp/'atlas-stop'
frozen=read(stop/'run1/frozen.json')
sy=dict(zip(frozen['labels'],frozen['symbols']))
if deep:assert all(tok.encode(y,add_special_tokens=False)==[v] for y,v in sy.items())
assert sha(stop/'run1/answers.jsonl')=='7de79e5cbc2e40785a167a5b2f40b796d60acfa64c83b6d43c897b97201bbff0'
assert sha(stop/'run1/result.json')==sha(stop/'run2/result.json')
assert sha(stop/'run1/answers.jsonl')==sha(stop/'run2/answers.jsonl')
assert frozen['weights']==read(stop/'run2/frozen.json')['weights']
answers=[]; report={}; edges=set(); previous=set()
def run(study,num,arms,groups,n):
    root=exp/('atlas-'+study)
    p=root/('run'+str(num))
    seal=read(p/'seal.json')
    test=read(p/'test-seal.json')
    done=read(p/'complete.json')
    frozen_run=read(p/'frozen.json')
    result=read(p/'result.json')
    key=read(root/'key.json')
    training=read(root/'training.json')
    qs={q['id']:q['q'] for q in read(root/'prompts.json')}
    loop=study=='loop'
    pair=study=='stop'
    maps=[training['route']] if loop else training['maps']
    assert set(qs)==set(key) and len(qs)==len(set(qs.values()))==n
    assert seal['epoch']<=frozen_run['epoch']<=test['epoch']
    assert test['prompts']==sha(root/'prompts.json') and test['candidate']==sha(p/'frozen.json')
    assert done['rows_sha']==sha(p/'answers.jsonl') and all(done['replay'].values())
    assert read(p/'integrity.json')==dict(unchanged=True,restored=True,noop=[120,120] if pair else n if loop else [144])
    for name,d in seal['inputs'].items():
        f=root/name
        if f.is_file():assert sha(f)==d,f
        elif deep:assert sha(base/name)==d,name
        else:assert read(stop/'run1/seal.json')['inputs'][name]==d
    if not loop:
        assert frozen_run['symbols']==frozen['symbols'] and frozen_run['labels']==list(sy) and frozen_run['end']==end
        for name in ['end','sham']:assert frozen['weights'][name]==frozen_run['weights'][name]
        fit=training['fit']+training['protect']+[x['q'] for x in training['stop']]
        assert len(set(fit))==336 and not set(fit).intersection(qs.values())
        assert not set(sy).intersection(x['word'] for x in training['stop'])
    if num==1:
        assert not previous.intersection(qs.values())
        previous.update(qs.values())
    if deep:
        def table(context):
            return {k:tok.apply_chat_template([dict(role='system',content=seal['system']),dict(role='user',content=context+q)],tokenize=True,enable_thinking=False,add_generation_prompt=True,return_dict=False) for k,q in qs.items()}
        plain=table('')
        tables={'A':plain,'K':table(seal['registry'])} if loop else plain
        assert sha256(json.dumps(tables).encode()).hexdigest()==test['ids']
    records=list(map(json.loads,(p/'answers.jsonl').read_text().splitlines()))
    rows={(x.get('world',0),x['arm'],x['id']):x for x in records}
    assert len(rows)==len(records)==done['total']
    assert set(rows)==set(itertools.product(range(len(maps)),arms,qs))
    for (w,a,q),r in rows.items():
        t=r['tokens']
        assert 1<=len(t)==r['nout']<=6 and end not in t[:-1]
        assert r['finish']==('stop' if t[-1]==end else 'length') and (t[-1]==end or len(t)==6)
        if deep:
            assert r['nin']==len((tables['K'] if a=='K' else plain)[q])
            assert decode(t[:-1] if t[-1]==end else t)==r['final'],(study,w,a,q)
        if not loop:
            assert len(t)==len(r['end_margin'])
            assert all(g>=0 if v==end else g<=0 for v,g in zip(t,r['end_margin']))
        if a=='Z':assert t==rows[w,'A',q]['tokens']
    summary=dict(sha=done['rows_sha'],records=len(rows),worlds=[])
    for w,m in enumerate(maps):
        assert set(m)==set(m.values())==set(sy)
        seen=set();x='Apple'
        while x not in seen:seen.add(x);x=m[x]
        assert x=='Apple' and len(seen)==24
        if num==1:
            assert not edges.intersection(m.items())
            edges.update(m.items())
        def gold(q):return key[q][w] if pair else key[q]
        def row(a,q):return rows[w,a,q]
        def t(a,q):return row(a,q)['tokens']
        def ok(a,q):return t(a,q)[-1]==end and text_ok(row(a,q)['final'],gold(q),pair)
        def ids(g):return [i for i in qs if i[0] in g]
        forward=ids('FV')
        guards=ids('OMCG')
        for q in ids('FVRTU'):
            origin,=[s for s in sy if re.search(r'\b'+s+r'\b',qs[q])]
            dest=m[origin] if q[0] in 'FV' else m[m[origin]] if q[0]=='T' else next(k for k,v in m.items() if v==origin)
            assert gold(q)==dest,(q,origin,dest,gold(q))
        for q in ids('OMC'):assert gold(q) in qs[q]
        eligible=[q for q in forward if t('F',q)[0]==sy[gold(q)] and not ok('F',q) and t('F',q)[1]!=end]
        stats={}
        for a in arms:
            score={g:sum(ok(a,q) for q in ids(g)) for g in groups}
            reported=(result['worlds'][w]['stats'] if pair else result['scores'] if loop else result['stats'])[a]
            assert all(reported[g]==v for g,v in score.items()),(study,w,a,score,reported)
            restored=[q for q in eligible if t(a,q)==[sy[gold(q)],end]]
            def losses(b,g):return [q for q in g if ok(b,q) and not ok(a,q)]
            score.update(first=sum(t(a,q)[0]==sy[gold(q)] for q in forward),restored=len(restored),
                changes=sum(t(a,q)[0]!=t('F',q)[0] for q in forward),lost_targets=len(losses('F',forward)),
                lost_A=len(losses('A',guards)),lost_F=len(losses('F',guards)),
                changed_wrong=sum(not ok('F',q) and not ok(a,q) and t('F',q)!=t(a,q) for q in guards),
                blanks=sum(not row(a,q)['final'] for q in qs),cut=sum(t(a,q)[-1]!=end for q in qs))
            if pair and a in 'EH':
                prev=result['worlds'][w]['primary' if a=='E' else 'sham']
                assert set(restored)==set(prev['restored']) and set(eligible)==set(prev['eligible'])
            if a=='E':
                for q in restored:assert row('F',q)['end_margin'][1]<=0<=row('E',q)['end_margin'][1]
            stats[a]=score
        if num==1:
            for q in qs:
                detail=dict(study=study,world=w+1,id=q,question=qs[q],key=gold(q),overrun=q in eligible)
                for a in arms:
                    detail[a]=row(a,q)['final']
                    detail[a+'_ok']=ok(a,q)
                    detail[a+'_tokens']=' '.join(map(str,t(a,q)))
                answers.append(detail)
        item=dict(eligible=len(eligible),stats=stats)
        if pair and deep and num==1:
            sweep={}
            for bias in ['first only',0,4,8,12,16,20,24,28,32]:
                ties=0;passed=[]
                for q in forward+guards:
                    ts=t('F',q)
                    if bias=='first only':idx=int(ts[0]!=end)
                    else:
                        idx=len(ts)
                        for j,g in enumerate(row('F',q)['end_margin']):
                            ties+=int(g+bias==0)
                            if g+bias>0 or ts[j]==end:idx=j;break
                    if idx<len(ts) and text_ok(decode(ts[:idx]),gold(q),True):passed.append(q)
                sweep[str(bias)]=dict(forward=len(set(passed)&set(forward)),guards=len(set(passed)&set(guards)),ties=ties,
                    lost_F=sum(ok('F',q) and q not in passed for q in guards))
            item['exploratory']=sweep
        summary['worlds'].append(item)
    report[study+str(num)]=summary
run('loop',1,'AKFLPDHZ','F R U RU T O G OG'.split(),96)
for num in (1,2):run('stop',num,'AFEHSPJZ','F V FV R T O M G OMG'.split(),120)
run('bias',1,'AFEBHSCZ','F V FV O M C G OMCG'.split(),144)
run('bias',2,'AFEBHSCZ','F V FV O M C G OMCG'.split(),144)
bias=exp/'atlas-bias'
for name in ('answers.jsonl','result.json'):
    assert sha(bias/'run1'/name)==sha(bias/'run2'/name)
assert read(bias/'run1/frozen.json')['weights']==read(bias/'run2/frozen.json')['weights']
assert len(edges)==96
print(json.dumps(dict(deep=deep,unique_edges=len(edges),records=sum(v['records'] for v in report.values()),studies=report),indent=2))
if '--csv' in sys.argv:
    with (here/'pairs.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,lineterminator="\n",fieldnames=list(dict.fromkeys(k for x in answers for k in x)))
        writer.writeheader();writer.writerows(answers)
