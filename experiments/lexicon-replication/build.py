"""One self-contained inspection page and a long CSV for all scored cases."""
from score import D,score,read,data,ok
import csv,json,sys
def extract(p,rows):
    g=lambda k:read(p/(k+'.json'))
    s=score(p);assert s==g('scores')
    inv=read(D/'scope.json');raw=data(p)
    cases={}
    for label,letters in [('main','ABCD'),('dual','XY')]:
        q=read(D/'questions.json');k=read(D/'key.json')
        r=g('routes')
        ix=[i for i in q if i[0] in letters]
        ctx=g('reference');probes=g('tokens')['probe']
        ar={a:raw[a] for a in 'NGFDWUHRCL'}
        def one(i):
            return dict(cost=sum(len(probes[i+str(j)]) for j in [0,1]),q=q[i],gold=k[i],on=r[i]['on'],choice=r[i].get('choice',r[i]['entity'] if r[i]['on'] else None),names=r[i]['names'],deltas=r[i]['deltas'],
                reference=ctx['text'][i],answers={a:results[i] for a,results in ar.items()})
        cases[label]={i:one(i) for i in ix}
        for i in ix:
            w=ar['W'][i]['trace']
            for a,v in ar.items():
                row=v[i];reused=a=='L' and i not in ctx['lookup']
                probes_for_arm=(sum(len(probes[i+str(j)]) for j in range(2)) if a not in 'NU' else 0)
                rows.append(dict(model=p.name,panel=label,id=i,arm=a,kind='dual' if label=='dual' else 'target' if i[0] in 'AC' else 'guard',
                    prompt=ctx['text'][i] if a=='C' else q[i],expected=k[i],raw_json=json.dumps(row['text'],ensure_ascii=False),
                    exact=int(ok(row,k[i])),new_error=int(ok(ar['N'][i],k[i]) and not ok(row,k[i])),normal_stop=int(row['stop']) if row['ids'] else '',
                    ids=' '.join(map(str,row['ids'])),input_tokens=row['input'],output_tokens=len(row['ids']),probe_tokens=probes_for_arm,
                    policy_on=int(r[i]['on']),policy_choice=cases[label][i]['choice'],winning_name=list(inv['allow'].values())[w['index']],
                    largest_read=max(w['read']),write_norm=row.get('trace',{}).get('norm',''),
                    mode='native_replay' if reused else 'lookup' if a=='L' else 'generated'))
    return dict(cases=cases,s=s,ids=list(inv['allow']),names=inv['allow'],meta=g('candidates'),elapsed=g('complete')['seconds'])
def build(n):
    p=D/('run'+n)
    rows=[]
    out={k:extract(p/k,rows) for k in ['8b','4b']}
    assert len(rows)==3120
    with (p/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    html=(D/'template.html').read_text()
    assert html.count('___DATA___')==1
    (p/'preview.html').write_text(html.replace('___DATA___',json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c')))
    print('Exported',len(rows),'comparisons')
if __name__=='__main__':build(sys.argv[1])
