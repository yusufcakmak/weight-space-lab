"""Render the local English draft from verified run 1 outcomes."""
from pathlib import Path
import html,json,hashlib,sys,subprocess
from score import score
D=Path(__file__).resolve().parent
p=D/'run1'
def read(f):return json.loads(f.read_text())
g=lambda k,m:read(p/m/(k+'.json'))
s={}
for m in ['8b','4b']:
    subprocess.run([sys.executable,'-B',str(D/'audit.py'),'1',m],check=True)
    s[m]=score(p/m)
    assert s[m]==g('scores',m) and s[m]['milestone'] and s[m]['dual'] and not s[m]['paired'] and not s[m]['sparse']
    assert s[m]['readers']['guard']['activated']==0 and s[m]['readers']['target']['activated']==52
assert g('complete','8b')['epoch']<=g('seal','4b')['epoch']
questions=read(D/'questions.json');key=read(D/'key.json')
def v(m,a):return s[m]['arms'][a]
def hits(m,a,l='target'):return v(m,a)[l]['ok']
def lost(m,a):return v(m,a)['guard']['lost']
def ok(x,i):return x[i]['stop'] and x[i]['text'].strip()==key[i]
assert [len(lost(m,'U')) for m in ['8b','4b']]==[2,31]
assert [hits(m,'N','guard') for m in ['8b','4b']]==[23,40]
assert [hits(m,'U','guard') for m in ['8b','4b']]==[22,9]
assert len({i[1:] for i in lost('4b','U')})==18
assert [len(v(m,'W')['target']['fix']) for m in ['8b','4b']]==[31,19]
assert [len({i[1:] for i in v(m,'W')['target']['fix']}) for m in ['8b','4b']]==[21,10]
assert all(v(m,'W')['guard']['lost']==[] and v(m,'W')['target']['lost']==[] for m in s)
assert all(hits(m,'W','dual')==52 and len(v(m,'W')['XY'])==26 for m in s)
assert all(s[m]['readers'][l]['resolved']==52 for m in s for l in ['guard','target','dual'])
assert all(s[m]['readers'][l]['read']==52 for m in s for l in ['target','dual'])
mat={}
for a in 'NWU':
    x=g(a,'4b')
    for gr,letters in [('target','AC'),('control','BD')]:
        items=[]
        for l in letters:
            for j in range(1,27):
                i=l+str(j).zfill(2)
                flag='hit' if ok(x,i) else ('lost' if i in lost('4b',a) else 'miss')
                items.append(f'<i class="{flag}" title="{i} · {flag}"></i>')
        mat[a+gr]=''.join(items)
def line(a,l,caption):
    label='target' if l=='target' else 'guard'
    return f'<div class="dotline"><span>{caption}</span><div class="dots">{mat[a+l]}</div><b>{hits("4b",a,label)}/52</b></div>'
matrix=''.join(line(a,l,b) for a,l,b in [('U','target','<strong>Targets</strong> Always on'),('W','target','<strong>Targets</strong> With gate'),('U','control','<strong>Controls</strong> Always on'),('W','control','<strong>Controls</strong> With gate')])
pair=[]
for i,word in [('C07','farewell'),('D07','welcome')]:
    doc={a:g(a,'4b')[i] for a in 'NUW'}
    assert all(z['stop'] for z in doc.values()) and doc['W']['trace']['index']==6
    part=html.escape(questions[i]).replace('the '+word+'?',f'the <mark>{word}</mark>?')
    pair.append(dict(q=part,word=word,answer=key[i],id=i,raw=[z['text'] for z in doc.values()],gate=g('routes','4b')[i]['on']))
assert [x['raw'] for x in pair]==[['lmb','lam','lam'],['glg','lam','glg']]
assert g('W','8b')['A14']['text']=='pa' and g('W','8b')['A14']['stop'] and key['A14']=='pan'
assert g('W','8b')['C14']['text']=='pan'
labels=dict(N='Native model',G='Earlier all-position edit',F='Last position only',D='Full mixture at matched size',W='Single direction with gate',U='Single direction always on',H='Shuffled direction',R='Direction chosen externally',C='Record in prompt',L='Direct lookup')
rows=[]
for a,label in labels.items():
    values=[f'{hits(m,a)}/52' for m in s]+[f'{len(lost(m,a))}' for m in s]
    css='primary' if a=='W' else ''
    rows.append(f'<tr class="{css}"><td>{label}</td>'+''.join('<td>'+x+'</td>' for x in values)+'</tr>')
assert [hits(m,'W') for m in s]==[51,52] and [hits(m,'D') for m in s]==[51,52]
assert [hits(m,'G') for m in s]==[50,52] and [hits(m,'C') for m in s]==[50,50]
assert [s[m]['probe_tokens'] for m in s]==[34880,35296]
assert [v(m,'W')['input'] for m in s]==[10384,10332]
assert [v(m,'W')['output'] for m in s]==[356,352]
assert [len(v(m,'W')['AC']) for m in s]==[25,26]
doc=(D/'story.html').read_text().replace('___DOTS___',matrix).replace('___RAW___',json.dumps(pair,ensure_ascii=False)).replace('___TABLE___',''.join(rows))
with (p/'article.html').open('w') as f:f.write(doc)
print('Verified and rendered local article',len(doc))
