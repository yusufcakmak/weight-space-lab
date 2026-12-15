"""Independent recount with tokenizers. No policy, scoring or MLX imports."""
from pathlib import Path
import json,hashlib,sys,math,re
from tokenizers import Tokenizer
D=Path(__file__).resolve().parent
p=D/('run'+sys.argv[1])/sys.argv[2]
read=lambda t:json.loads(t.read_text())
sha=lambda t:hashlib.sha256(t.read_bytes()).hexdigest()
g=lambda k:read(p/(k+'.json'))
get=lambda k:read(D/(k+'.json'))
P=D.parent/'lexicon-transfer'
def audit():
    assert __debug__
    s=g('scores');seal=g('seal');t=seal['epoch']
    for f,h in get('parent').items():assert sha(P/f)==h
    for f,h in seal['study'].items():assert sha(D/f)==h
    for label in ['test-seal','route-seal','outcomes']:
        st=g(label);assert t<=st['epoch'];t=st['epoch']
        for f,h in st['files'].items():assert sha(p/f)==h
    done=g('complete');assert done['epoch']>=t and done['weights_and_inputs_unchanged'] and done['restored']
    c=g('candidates')
    assert c['modelKey']==p.name and c['layer']==dict(zip(['8b','4b'],[30,27]))[p.name]
    assert read(p.parent/'freeze.json')['epoch']<=seal['epoch'] and seal['common']==sha(p.parent/'freeze.json')
    assert read(p.parent/'freeze.json')['inputs']==seal['study']
    history=read(D.parent/'atlas-cross/run1'/p.name/'seal.json')
    assert history['weights']==seal['model']
    assert c['arms']['B']['rankU']==c['arms']['B']['rankV']==26
    path=D.parents[2]/'wsp-lab/models'/history['model']/'tokenizer.json'
    assert sha(path)==seal['model']['tokenizer.json']
    tok=Tokenizer.from_file(str(path));eos=set(c['eos'])
    assert tok.token_to_id('<|im_end|>') in eos and c['choice_ids']==[[tok.token_to_id(v)] for v in 'AB']
    train=get('train');ids=train['selected'];q=get('questions');k=get('key')
    assert c['selected']==ids and len(ids)==26 and len(q)==len(set(q.values()))==156 and set(q)==set(k)
    approved={train['src'][i][0]:train['src'][i][1] for i in ids}
    assert list(map(list,approved.items()))==get('source')['targets']
    assert all(len(tok.encode(y,add_special_tokens=False).ids)==1 for y in approved.values())
    peers=dict(get('source')['peers']);ref=approved|peers
    assert len(ref)==52
    historytext='\n'.join((P/f).read_text() for f in get('parent') if f.endswith('.json') and 'scores' not in f and 'seal' not in f)
    for name in ref:assert not re.search(r'(?<!\w)'+re.escape(name)+r'(?!\w)',historytext,re.I)
    for x in ['lexicon-position','lexicon-scope','lexicon-readout']:
        assert not set(q.values())&set(read(D.parent/x/'questions.json').values())
    assert not set(q.values())&set(train['train'].values())
    tokens=g('tokens');routes=g('routes');record=g('reference');prompts=g('prompts')
    assert len(tokens['train'])==len(train['train'])==490
    for i,q0 in train['train'].items():assert q0 in tok.decode(tokens['train'][i],skip_special_tokens=False)
    assert len(prompts)==len(tokens['probe'])==312
    expected={};decisions={};on=set()
    for i,text in q.items():
        names=sorted([n for n in ref if re.search(r'\b'+re.escape(n)+r'\b',text)],key=text.index)
        assert len(names)==2 and names==routes[i]['names']
        first=['code for the brochure.','code identifies the welcome?','code describes the cover?']
        last=['code for the podcast.','code identifies the farewell?','code describes the appendix?']
        assert sum(v in text for v in first+last)==1
        who=names[int(any(v in text for v in last))]
        assert ref[who]==k[i];expected[i]=who
        assert text in tok.decode(tokens['test'][i],skip_special_tokens=False)
        for j in (0,1):
            a,b=names if j==0 else names[::-1]
            pid=i+str(j)
            assert text+'\nA) '+a+'\nB) '+b+'\n' in prompts[pid]
            assert prompts[pid] in tok.decode(tokens['probe'][pid],skip_special_tokens=False)
        left,right=routes[i]['deltas']
        selected=None if left==right else names[int(right>left)]
        assert routes[i]['choice']==selected
        decisions[i]=selected
        if selected in approved:
            on.add(i)
            assert routes[i]['index']==list(approved).index(selected)
            assert record['lookup'][i]==approved[selected]
            assert 'for '+selected+' is '+approved[selected]+'.\n'+text in record['text'][i]
        else:assert i not in record['lookup'] and record['text'][i]==text
        assert routes[i]['on']==(i in on)
        assert record['text'][i] in tok.decode(record['tokens'][i],skip_special_tokens=False)
    assert all(len([1 for x,y in zip(q[l+i].split(),q[r+i].split()) if x!=y])==1 for l,r in ('AB','CD','XY') for i in ids)
    def decode(v):
        seq=v['ids'];stop=seq[-1] in eos
        assert stop==v['stop'] and not (eos & set(seq[:-1])) and 1<=len(seq)<=4 and (stop or len(seq)==4)
        text=tok.decode(seq[:-1] if stop else seq,skip_special_tokens=False)
        assert text==v['text']
        return text.strip() if stop else None
    raw={a:g(a) for a in list('NGFDWUHRCZ')+['replay']}
    assert all(set(r)==set(q) for r in raw.values())
    hits={a:{i for i,v in r.items() if decode(v)==k[i]} for a,r in raw.items()}
    hits['L']={i for i in q if (record['lookup'][i]==k[i] if i in on else i in hits['N'])}
    for a,r in raw.items():
        assert all(v['input']==len((record['tokens'] if a=='C' else tokens['test'])[i]) for i,v in r.items())
    for i in q:
        for a in ('Z','replay'):assert raw[a][i]['ids']==raw['N'][i]['ids']
        assert raw['W'][i]['ids']==raw['U' if i in on else 'N'][i]['ids']
        w=raw['W'][i]['trace'];j=w['read'].index(max(w['read']))
        assert len(w['read'])==26 and j==w['index']
        for a in 'WDHUFR':
            tr=raw[a][i]['trace']
            assert tr['index']==j
            if a=='F':continue
            v=routes[i]['index'] if a=='R' else j
            size=1.25*c['column_norms'][v] if i in on or a=='U' else 0
            assert math.isclose(size,tr['norm'],rel_tol=.0001,abs_tol=1e-5)
    sets={l:{l+i for i in ids} for l in 'ABCDXY'}
    sets.update(target=sets['A']|sets['C'],guard=sets['B']|sets['D'],dual=sets['X']|sets['Y'])
    for l in ['target','guard','dual']:
        ix=sets[l]
        assert s['readers'][l]['resolved']==sum(decisions[i]==expected[i] for i in ix)
        assert s['readers'][l]['activated']==len(ix&on)
        if l!='guard':assert s['readers'][l]['read']==sum(list(approved)[raw['W'][i]['trace']['index']]==expected[i] for i in ix)
    for a,z in s['arms'].items():
        for l,ix in sets.items():
            stat=z[l]
            assert stat['cut']==(0 if a=='L' and ix<=on else sum(not raw['N'][i]['stop'] for i in ix-on) if a=='L' else sum(not raw[a][i]['stop'] for i in ix))
            assert stat['n']==len(ix) and stat['ok']==len(ix&hits[a])
            assert set(stat['lost'])==(hits['N']-hits[a])&ix and set(stat['fix'])==(hits[a]-hits['N'])&ix
        for seq in ('AC','BD','ABCD','XY'):
            assert set(z[seq])=={i for i in ids if all(ll+i in hits[a] for ll in seq)}
        assert z['pairs']==sum(l+i in hits[a] and r+i in hits[a] for l,r in ('AB','CD') for i in ids)
        assert set(z['vsG']['lost'])==(hits['G']-hits[a])&sets['target']
    for k0,v in s['diff'].items():
        h={a:set(s['arms'][a]['AC']) for a in ['W',k0]}
        w=h['W']-h[k0];l=h[k0]-h['W'];n=len(w|l)
        pval=min(1.,sum(math.factorial(n)/math.factorial(j)/math.factorial(n-j) for j in range(min(len(w),len(l))+1))*2**(1-n))
        assert set(v['wins'])==w and set(v['losses'])==l and v['net']==len(w)-len(l) and abs(v['p']-pval)<1e-10
    target=sets['target']
    milestone=len(hits['W']&target)>=47 and not (hits['N']-hits['W'])&(target|sets['guard']) and not (hits['G']-hits['W'])&target
    gain=lambda a:s['diff'][a]['net']>=6 and s['diff'][a]['p']<=.05
    paired=milestone and gain('G') and len(hits['W']&target)-len(hits['H']&target)>=6
    assert (milestone,paired,paired and gain('D'))==(s['milestone'],s['paired'],s['sparse'])
    assert s['dual']==(len(hits['W']&sets['dual'])>=47 and len(s['arms']['W']['XY'])>=21)
    print('Verified 1716 generations, 312 recorded role probes, replay and measured write norms')
audit()
