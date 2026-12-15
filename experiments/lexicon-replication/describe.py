"""Descriptive diagnostics, outside the frozen decision rules. No training or selection."""
from pathlib import Path
import json,sys
from tokenizers import Tokenizer
D=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text())
q=load(D/'questions.json');key=load(D/'key.json');src=load(D/'source.json')
def describe(p):
    g=lambda k:load(p/(k+'.json'))
    na,wr,sh,mix,prev=[g(v) for v in 'NWHDG']
    model=load(D.parent/'atlas-cross/run1'/p.name/'seal.json')['model']
    tok=Tokenizer.from_file(str(D.parents[2]/'wsp-lab/models'/model/'tokenizer.json'))
    routes=g('routes');tar=src['targets']
    def good(x,i):return x[i]['stop'] and x[i]['text'].strip()==key[i]
    out={'code_lengths':{k:[len(tok.encode(y,add_special_tokens=False).ids) for n,y in src[k]] for k in ['targets','peers']}}
    for tag,ls in [('target','AC'),('guard','BD'),('dual','XY')]:
        ix=[i for i in q if i[0] in ls]
        winner=lambda i:tar[wr[i]['trace']['index']]
        filt=lambda fn:[i for i in ix if fn(i)]
        out[tag]=dict(native_errors=filt(lambda i:not good(na,i)),write_errors=filt(lambda i:not good(wr,i)),
            same_sequence=filt(lambda i:na[i]['ids']==wr[i]['ids']),
            right_read_wrong_output=filt(lambda i:winner(i)[1]==key[i] and not good(wr,i)),
            wrong_read_right_output=filt(lambda i:winner(i)[1]!=key[i] and good(wr,i)),
            correct_when_enabled=filt(lambda i:routes[i]['on'] and good(wr,i)),
            any_harm=filt(lambda i:good(na,i) and not good(wr,i)),
            wins_dense=filt(lambda i:good(wr,i) and not good(mix,i)),
            losses_dense=filt(lambda i:not good(wr,i) and good(mix,i)),
            wins_previous=filt(lambda i:good(wr,i) and not good(prev,i)),
            losses_previous=filt(lambda i:not good(wr,i) and good(prev,i)),
            on=filt(lambda i:routes[i]['on']),
            written_winner=filt(lambda i:routes[i]['on'] and wr[i]['text'].strip()==winner(i)[1] and wr[i]['stop']))
    return out
if __name__=='__main__':
    for m in sys.argv[2:]:
        p=D/('run'+sys.argv[1])/m
        details=describe(p)
        print(m,details['code_lengths']['peers'])
        for label in ('target','guard','dual'):
            d=details[label]
            print(label,' '.join(k+'='+str(len(v)) for k,v in d.items()))
        (p/'descriptive.json').write_text(json.dumps(details,indent=2))
