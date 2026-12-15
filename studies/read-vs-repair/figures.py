"""Prepare the two evidence figures as SVG. Run from the repository root."""
from pathlib import Path
import numpy as np
import json
D=Path(__file__).resolve().parent
E=D.parents[1]/'experiments'
read=lambda f:json.loads(f.read_text())
A=E/'lexicon-column-audit';B=E/'lexicon-model-check'
old,new=[read(p/'run1/summary.json')['panels'] for p in (A,B)]
labels=[w for n,w in read(B/'key.json')['B']]
words=list(read(B/'vocabulary.json'))
samples={}
for p in sorted((B/'run1/B/batches').glob('grid-*.npz')):
    with np.load(p,allow_pickle=False) as z:
        arr=z['z']
        for j,k in enumerate(z['ids'].tolist()):
            if k[0]=='P':samples[k]=arr[:,j].astype(float)
assert len(samples)==12
avg=np.mean(list(samples.values()),axis=0);delta=avg[1]-avg[3:29]
assert [words[t] for t in np.argmax(delta,axis=1)]==labels
m=delta[:,[words.index(w) for w in labels]]
def start(bg):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="840" viewBox="0 0 1500 840"><rect width="1500" height="840" fill="{bg}"/>']
def text(x,y,s,size=26,col='#ecf4eb',font='Arial',weight=400,more=''):
    parts.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{col}" font-weight="{weight}" {more}>{s}</text>')
def rect(x,y,w,h,c,rx=0):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{rx}"/>')
def save(stem):
    (D/(stem+'.svg')).write_text('\n'.join(parts+['</svg>']))
mint='#89e4bd';amber='#ffad7e';pale='#bcd2cc';bg='#0d292c'
parts=start(bg)
text(69,75,'WEIGHT SPACE LAB    /    STUDIES 22–24',23,pale,'Menlo')
text(1430,75,'QWEN3.5–4B    /    BF16',23,pale,'Menlo',400,'text-anchor="end"')
rect(70,104,1360,2,'#496261')
text(64,304,'52/52',170,mint,'Georgia')
text(75,375,'trained targets identified',47)
rect(77,440,490,2,'#496261')
text(70,596,'7',155,amber,'Georgia')
text(188,546,'correct answers',48)
text(188,607,'turned wrong',48)
text(77,687,'104 language-code questions',29,pale)
text(77,732,'69 correct before  →  81 after',29,pale)
x0=849;y0=170
text(x0,146,'PANEL B   /   26 DIRECTIONS × 26 CODES',20,pale,'Menlo')
for i,row in enumerate(m):
    text(x0-15,y0+i*21+15.5,labels[i],16,pale,'Menlo',400,'text-anchor="end"')
    for j,v in enumerate(row):
        t=abs(v)/np.abs(m).max()
        a=[30,61,64];b=[117,243,185] if v>0 else [255,149,98]
        c='#'+''.join(f'{round(u+(w-u)*t**.68):02x}' for u,w in zip(a,b))
        rect(x0+j*21,y0+i*21,19,19,c,2)
rect(x0,739,18,18,mint,2);text(x0+30,755,'Score fell',22,pale)
rect(x0+180,739,18,18,amber,2);text(x0+210,755,'Score rose when a direction was removed',18,pale)
save('readout')
ink='#142e32';green='#126a59';burn='#a53e20';muted='#476168'
parts=start('#f6f5ef')
text(66,72,'WEIGHT SPACE LAB    /    CONTEXT TEST',23,muted,'Menlo')
rect(66,102,1368,2,ink)
text(62,191,'Three panels cleared the threshold',69,ink,'Georgia')
text(68,250,'How much more did removing a direction affect its code on matching questions?',32,muted)
x=475;scale=1040
for j,(label,s) in enumerate([('Qwen3–8B   /   A',old['A']),('Qwen3–8B   /   B',old['B']),('Qwen3.5–4B   /   A',new['A']),('Qwen3.5–4B   /   B',new['B'])]):
    y=344+96*j
    text(69,y+32,label,34,ink)
    rect(x,y,scale*.8,43,'#e2e5df')
    v=s['adjusted'];color=green if s['context'] else burn
    rect(x,y,scale*v,43,color)
    text(1334,y+33,f'{v:.3f}',32,color,'Menlo',700)
parts.append(f'<path d="M{x+scale*.5} 322 V696" stroke="#16393c" stroke-dasharray="7 5" stroke-width="3"/>')
text(x+scale*.5,312,'0.5 logit cutoff',25,ink,'Arial',700,'text-anchor="middle"')
text(67,753,'Each bar is the mean across 26 fitted codes. The two panels use different codes.',27,muted)
text(67,795,'We required both panels to pass on each model. The 4B replication missed that criterion.',27,muted)
save('context')
