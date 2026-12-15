"""Build a self-contained offline view of the audited data. Copy depends on the observed results."""
import json,sys,hashlib,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent;P=D/sys.argv[1]
def read(p):return json.loads(p.read_text())
audit=read(P/'audit.json')
assert __debug__ and audit['decodes']==1106 and audit['parity']==158 and len(audit['hashes'])==6 and all(v['restored'] and v['unchanged'] for v in audit['sessions'])
assert all(hashlib.sha256((P/f).read_bytes()).hexdigest()==h for f,h in audit['hashes'].items())
study=read(P/'summary.json')
html=(D/'template.html').read_text()
copy=read(D/'copy.json');assert copy.pop('summary_hash')==audit['hashes']['summary.json']
for k,v in copy.items():html=html.replace('@@'+k+'@@',v)
html=html.replace('@@DATA@@',json.dumps(dict(s=study,a=audit,rows=read(P/'view.json')),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
assert '@@' not in html
f=P/'index.html'
if f.exists():assert f.read_text()==html
else:
    with f.open('x') as stream:stream.write(html)
print(f,len(html))