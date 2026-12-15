"""A text-only scope decision before any answer generation. No code or item ID input."""
import re,math
def evidence(text,inventory):
    def mentions(n):return re.search(r'(?<!\w)'+re.escape(n)+r'(?!\w)',text)
    names=sorted([v for v in inventory['catalog'] if mentions(v)],key=lambda n:mentions(n).start())
    allow=set(inventory['allow'].values())
    hits=[w for w in names if w in allow]
    matched='ISO 639-2' in text and len(hits)==1
    return dict(names=names,entity=hits[0] if matched else None,literal=matched,
        strict=matched and len(names)==1,ask='ISO 639-2' in text and len(names)==2 and len(hits)>0)
def prompts(text,meta):
    if not meta['ask']:return []
    a,b=meta['names']
    return [f'Identify the one language whose code is requested in this question. Do not solve for the code. Select its name.\nQuestion: {text}\nA) {x}\nB) {y}\nReturn only the letter A or B.' for x,y in [(a,b),(b,a)]]
def decide(m,deltas,inventory):
    assert m['ask'] and len(deltas)==2 and all(math.isfinite(x) for x in deltas)
    d=deltas[0]-deltas[1]
    who=(m['names'][0] if d>0 else m['names'][1]) if d else None
    idx=next((j for j,n in enumerate(inventory['allow'].values()) if n==who),-1)
    return dict(choice=who,index=idx,on=idx>=0,deltas=deltas)
