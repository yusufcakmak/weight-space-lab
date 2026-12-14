"""Post hoc token margin contrasts, using already saved greedy forward logits."""
from pathlib import Path
from statistics import median
import json,sys
h=Path(__file__).resolve().parent;d=h/('run'+sys.argv[1])
load=lambda p:json.loads(p.read_text())
key=load(h/'key.json');r=load(d/'answers.json')
T=sorted(i for i in r if i[0]=='T')
def margin(i,a):
    z=r[i][a]['logits'];t='ABCD'.index(key[i]['y'])
    return z[t]-z[t^1],max(z[t],z[t^1])-max(z[t^2],z[t^3])
def points(b,a):
    return [(i,*[x-y for x,y in zip(margin(i,a),margin(i,b))]) for i in T]
def stats(p):
    return [(sum(x<0 for x in v),sum(x==0 for x in v),sum(x>0 for x in v),median(v)) for v in list(zip(*p))[1:]]
def svg():
    p=points('D','DS')
    (neg,eq,pos,med),(yn,ye,yp,ym)=stats(p)
    assert len(p)==64
    xmax=5*(1+int(max(abs(x) for _,x,y in p)//5));ymax=5*(1+int(max(y for _,x,y in p)//5))
    assert yn==ye==0
    X=lambda x:420+340*x/xmax
    Y=lambda y:410-300*y/ymax
    parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 506" role="img" aria-labelledby="a b"><title id="a">Sefer türü eklenince yön puanındaki değişim</title>',
           f'<desc id="b">Sefer türü puan farkı {yp} satırda arttı. Yön puan farkı {neg} satırda azaldı.</desc>',
           '<rect width="840" height="506" fill="#fff"/><g font-family="system-ui,sans-serif" fill="#183742">',
           '<text x="42" y="37" font-size="22" font-weight="700">Yön ekine sefer türü eklenince</text>',
           f'<text x="42" y="67" font-size="15">64 soruda puan farkının değişimi · Sefer türü {yp} artış · Yön {neg} düşüş, {pos} artış</text>',
           '<text x="78" y="96" font-size="14">Sefer türü ↑</text>',
           '<rect x="80" y="110" width="340" height="300" fill="#fff3eb"/><rect x="420" y="110" width="340" height="300" fill="#e7f6f3"/>']
    for x in range(-xmax,xmax+1,5):
        col='#26434e' if x==0 else '#d0dcd9'
        parts.append(f'<path d="M{X(x)} 110v300" stroke="{col}"/><text x="{X(x)}" y="434" text-anchor="middle" font-size="14">{x}</text>')
    for y in range(0,ymax+1,5):
        parts.append(f'<path d="M80 {Y(y)}h680" stroke="#d0dcd9"/><text x="64" y="{Y(y)+5}" text-anchor="end" font-size="14">{y}</text>')
    for i,x,y in p:
        c='#b2451e' if x<0 else '#007463'
        parts.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="5" fill="{c}" fill-opacity=".73" stroke="white"><title>{i} · yön {x:+g} · sefer türü {y:+g}</title></circle>')
    parts+=['<text x="420" y="463" font-size="15" text-anchor="middle">← Yön farkı azaldı                          Yön farkı arttı →</text>',
            f'<text x="420" y="490" font-size="13" text-anchor="middle">Medyan değişim · yön {med:+g} · sefer türü {ym:+g} · logit · test sonrası inceleme</text></g></svg>']
    return '\n'.join(parts)
if __name__=='__main__':
    if '--stats' in sys.argv:
        for a,b in [('N','S'),('D','DS'),('N','D'),('N','DS')]:print(a,b,stats(points(a,b)))
    else:print(svg())
