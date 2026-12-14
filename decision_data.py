"""Pack verified public records for the static reader. Run from repo root."""
from pathlib import Path
import json
root=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
bundle={}
for n,name in [('8','atlas-factorial'),('9','atlas-margin')]:
    path=root/'experiments'/name;run=path/'run1'
    prompts={item['id']:item['q'] for item in read(path/'prompts.json')}
    key=read(path/'key.json')
    raw=read(run/'answers.json')
    data=read(run/'scores.json')
    assert len(prompts)==len(raw)==(160 if n=='8' else 144)
    b=bundle[n]=dict(name=name,stats=data,rows={})
    for i in sorted(raw):
        b['rows'][i]=[prompts[i],key[i]['y'],{a:[v['text'] if v['finish']=='stop' else v['text']+' [cut]',v['logits']] for a,v in raw[i].items()}]
js='const panels='+json.dumps(bundle,ensure_ascii=False,separators=(',',':'))+';\n'
(root/'docs'/'atlas-records.js').write_text(js)
