"""Exploratory cross-template analysis of Studies 22–24. Read-only inputs, no fitting or generation."""
import csv,hashlib,io,itertools,json
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
new=R/'lexicon-model-check';old=R/'lexicon-column-audit'
studies={'8B':(old/'run1',R/'lexicon-cache-crossover/run1'),'4B':(new/'run1',new/'cross')}
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(f,b):
    p=D/f
    if p.exists():assert p.read_bytes()==b
    else:
        with p.open('xb') as t:t.write(b)
def table(f,rows):
    st=io.StringIO();w=csv.DictWriter(st,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    put(f,st.getvalue().encode('utf-8-sig'))
assert __debug__
manifest={};rows=[];data={};groups=[];pairs=[]
def summary(records):
    return {k:sum(r[k] for r in records) for k in ['missed','repaired','initial_correct','lost','net']}
for model,(base,x) in studies.items():
    for folder in (base,x):
        report=read(folder/'audit.json')
        for f,h in report['hashes'].items():
            assert sha(folder/f)==h
            manifest[str((folder/f).relative_to(R))]=h
        assert all(sha(folder.parent/f)==h for f,h in read(folder/'lock.json')['inputs'].items())
    m=read(base/'summary.json')['panels']
    df=[v for v in read(x/'view.json') if v['task']=='target']
    assert len(df)==104
    data[model]={v['id']:v for v in df}
    for arm in 'NE':
        raw=read(x/(arm+'.json'))
        assert sha(x/(arm+'.json'))==read(x/'sealed.json')['arms'][arm]
        for r in df:
            observed=raw[r['id']]
            assert observed['text']==r[arm] and observed['ids']==r[arm+'_ids']
            assert (observed['stop'] and observed['text'].strip()==r['code'])==r[arm+'_ok']
    for panel in 'AB':
        sites=m[panel]['rows']
        assert len(sites)==len(set(t['adjusted'] for t in sites))==26
        order=sorted(range(26),key=lambda j:sites[j]['adjusted'],reverse=True)
        prior=set(read(old/('panel'+panel+'.json')).values())
        local=[]
        for rank,j in enumerate(order,1):
            t=sites[j];both=[data[model][panel+c+'%02d'%j] for c in 'XY']
            assert all(v['code']==t['correct'] and v['label']==t['label'] and v['question'] not in prior for v in both)
            missed=sum(not r['N_ok'] for r in both)
            gain=sum(r['E_ok'] and not r['N_ok'] for r in both)
            lost=sum(r['N_ok'] and not r['E_ok'] for r in both)
            local.append(dict(model=model,panel=panel,rank=rank,half='upper' if rank<=13 else 'lower',
                code=t['correct'],label=t['label'],adjusted=t['adjusted'],missed=missed,repaired=gain,
                initial_correct=2-missed,lost=lost,net=gain-lost,question_1=both[0]['id'],question_2=both[1]['id']))
        rows.extend(local)
        for half in ['upper','lower']:
            groups.append(dict(model=model,panel=panel,half=half,**summary([t for t in local if t['half']==half])))
        # Within model, panel and N score, compare different repair counts in descending context-score order.
        for a,b in itertools.combinations(local,2):
            if a['missed']==b['missed']>0 and a['repaired']!=b['repaired']:
                pairs.append(dict(model=model,panel=panel,missed_each=a['missed'],higher=a['code'],lower=b['code'],
                    higher_repairs=a['repaired'],lower_repairs=b['repaired'],concordant=int(a['repaired']>b['repaired'])))
    allrows=[r for r in rows if r['model']==model]
    actual=summary(allrows);logged=read(x/'summary.json')['stats']['target']
    assert actual['initial_correct']==logged['N']['ok'] and actual['repaired']==len(logged['E']['gain']) and actual['lost']==len(logged['E']['loss'])
    for half in ['upper','lower']:
        groups.append(dict(model=model,panel='both',half=half,**summary([t for t in allrows if t['half']==half])))
    for p in ['A','B','both']:
        links=[r for r in pairs if r['model']==model and p in [r['panel'],'both']]
        print(model,p,'higher repaired more',sum(t['concordant'] for t in links),'of',len(links))
for g in groups:print(g['model'],g['panel'],g['half'],'fix',g['repaired'],'/',g['missed'],'loss',g['lost'],'/',g['initial_correct'],'net',g['net'])
shared=[]
for i in sorted(data['8B']):
    x=data['8B'][i];y=data['4B'][i];assert x['question']==y['question'] and x['code']==y['code']
    if not x['N_ok'] and not y['N_ok']:
        shared.append(dict(id=i,label=x['label'],code=x['code'],correct_8b=x['E_ok'],correct_4b=y['E_ok']))
print('both initially wrong',len(shared),'both repaired',sum(r['correct_8b'] and r['correct_4b'] for r in shared))
table('by_label.csv',rows);table('groups.csv',groups);table('pairs.csv',pairs);table('shared.csv',shared)
put('sources.json',json.dumps(manifest,sort_keys=True,indent=2).encode())
