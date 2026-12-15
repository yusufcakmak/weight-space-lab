"""Recount from both archived answer CSVs and render the secondary, cross-template comparison."""
from pathlib import Path
import csv,collections,io
D=Path(__file__).resolve().parent;R=D.parent
new=R/'lexicon-model-check'
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def save(f,b):
    if f.exists():assert f.read_bytes()==b
    else:
        with f.open('xb') as o:o.write(b)
matched=read(new/'run1/matched.csv');groups=read(D/'groups.csv')
models=[('8B',R/'lexicon-column-audit/run1',R/'lexicon-cache-crossover/run1'),('4B',new/'run1',new/'cross')]
summary=[];losses=[]
for m,original,follow in models:
    high={v['code'] for a in ('A','B') for v in sorted([v for v in matched if v['model']==m and v['panel']==a],key=lambda v:-float(v['extra']))[:13]}
    assert len(high)==26
    for source,p in [('separate',follow),('same',original)]:
        rows=read(p/'answers.csv');results={}
        if source=='separate':
            for v in rows:
                if v['task']=='target':
                    results[v['id']]={k:(v[k],v[k+'_stop']=='True',v['code']) for k in 'NE'}
        else:
            for v in rows:
                if v['arm'] in ['N','E']:
                    results.setdefault(v['panel']+v['question_id'],{})[v['arm']]=(v['answer'],v['normal_stop']=='True',v['expected'])
        assert len(results)==104
        for half in ['upper','lower']:
            c=collections.Counter()
            for i,v in results.items():
                w=v['N'][2];assert w==v['E'][2]
                if (w in high)!=(half=='upper'):continue
                n,e=[v[k][1] and v[k][0].strip()==w for k in 'NE']
                c[n,e]+=1
                if n and not e:losses.append(dict(model=m,templates=source,half=half,prompt=i,code=w,answer=v['E'][0]))
            assert sum(c.values())==52
            r=dict(model=m,templates=source,half=half,missed=c[False,False]+c[False,True],repaired=c[False,True],initial_correct=c[True,True]+c[True,False],lost=c[True,False])
            if source=='separate':
                ref=next(g for g in groups if g['model']==m and g['panel']=='both' and g['half']==half)
                assert all(int(ref[k])==r[k] for k in ('missed','repaired','initial_correct','lost'))
            summary.append(r);print(r)
def csvout(n,rows):
    stream=io.StringIO();out=csv.DictWriter(stream,fieldnames=list(rows[0]));out.writeheader();out.writerows(rows)
    save(D/n,stream.getvalue().encode('utf-8-sig'))
csvout('crosscheck.csv',summary);csvout('regressions.csv',losses)
assert len({r['code'] for r in losses if r['templates']=='separate'})==4
ss=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="866" viewBox="0 0 1440 866" role="img" aria-labelledby="title"><title id="title">Stronger context effects did not yield higher repair rates on separate templates in either Qwen model</title><rect width="1440" height="866" fill="#f7f6f0"/>']
def label(x,y,t,size=24,color='#163438',font='Arial',bold=400):
    ss.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-family="{font}" font-weight="{bold}">{t}</text>')
def rect(x,y,w,h,c):ss.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
label(58,59,'WEIGHT SPACE LAB     /     STUDIES 22–24',21,font='Menlo',bold=700)
label(995,59,'EXPLORATORY ANALYSIS',21,'#8f4128','Menlo',700)
rect(58,83,1324,2,'#163438')
label(58,157,'Stronger context effects, lower repair rates',52,font='Georgia')
label(58,208,'Same 52 language codes, two different question templates. Each half contains 26 codes and 52 questions.',25)
for x,hdr,note in [(58,'Errors repaired','Of answers originally wrong'),(752,'New errors','Of answers originally correct')]:
    label(x,293,hdr,32,font='Georgia');label(x,330,note,23,'#506465')
for j,name in enumerate(['Qwen3-8B  ·  4-bit','Qwen3.5-4B  ·  BF16']):
    yy=383+j*174
    rect(58,yy-29,1324,1,'#c9d5d1')
    label(58,yy,name,23,bold=700)
    for k,h in enumerate(['upper','lower']):
        row=next(r for r in summary if r['model']==models[j][0] and r['half']==h and r['templates']=='separate')
        y=yy+45+k*46
        for x,val,den,color in [(58,'repaired','missed','#12685e'),(752,'lost','initial_correct','#ae4e29')]:
            a,b=row[val],row[den];label(x,y,['Higher half','Lower half'][k],22)
            rect(x+148,y-19,266,20,'#e0e3dc');rect(x+148,y-19,round(266*a/b,2),20,color)
            label(x+436,y,f'{a}/{b}  ({100*a/b:.1f}%)',22,bold=700)
rect(58,695,1324,1,'#95aba8')
label(58,743,'Half assignments use the context effect from the original prompts, ranked separately within each model and panel.',22)
label(58,784,'The six new errors above involve four codes. On the original templates, six of nine new errors were in the higher half.',22)
label(58,825,'The same fitted labels recur across templates. This retrospective comparison needs validation on fresh labels.',22,'#506465')
ss.append('</svg>')
save(D/'context-and-repairs.svg',''.join(ss).encode())
