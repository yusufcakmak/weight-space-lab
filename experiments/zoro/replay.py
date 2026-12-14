"""Portable replay of the frozen experiment on Apple Silicon. Pass a local checkpoint directory and a new run name."""
import os,sys,time,json,hashlib,shutil,signal,fcntl,importlib.metadata,re
from pathlib import Path
H=Path(__file__).resolve().parent
assert __debug__ and len(sys.argv)==3 and re.fullmatch('run[0-9]+',sys.argv[2])
ROOT=OLD=H
BASE=Path(sys.argv[1]).resolve()
audit=json.loads((H/'audit.json').read_text())
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(path,obj):
    with path.open('x') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def disk():assert shutil.disk_usage(H).free>4*2**30
disk()
lock=(ROOT/'.model-run.lock').open('a')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
signal.alarm(1200)
out=H/sys.argv[2]
out.mkdir()
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',TOKENIZERS_PARALLELISM='false',HF_HUB_DISABLE_TELEMETRY='1',HF_HOME=str(out/'hf'),XDG_CACHE_HOME=str(out/'cache'))
paths=[BASE/'model.safetensors',OLD/'adapter.safetensors',OLD/'open-data.json',*sorted(BASE.glob('*.json'))]
paths+=[OLD/f'random{i}.safetensors' for i in (1,2,3)]
paths+=[H/f for f in ['replay.py','questions.json','key.json','protocol.md','score.py']]
def checks():return {p.name:sha(p) for p in paths}
start=time.monotonic()
hashes=checks()
assert list(hashes.values())[:2]==['f2d29621aab300336ad645567ff38c42aac755513006ef4e8a579cf7ef5256d8','8322d6e5f09fd6f4bdc239645cf577138fde7f6d7903a30827a0c4e3eff2929c']
assert all(hashes[k]==v for k,v in audit['input_sha256'].items())
qs=json.loads((H/'questions.json').read_text())
train=json.loads((OLD/'open-data.json').read_text())
assert len(train)==10
prefix="Context: Interpret fictional-character questions in Eiichiro Oda's manga/anime One Piece. Interpret real-world questions as real-world questions.\n"
strong="For One Piece, use the original manga's canon. Recall the crew roster and distinguish occupations, epithets and techniques. Identify the requested entity, even if the prompt mentions a different character. For general knowledge use standard real-world facts.\n"
def user(q):return dict(role='user',content=prefix+q)
examples=sum(([user(e['question']),dict(role='assistant',content=e['gold'])] for e in train),[])
arms=['A','D','E1','E2','E3','Z','B','F10','C']
def messages(q,a):
    tail='\nAnswer with only the requested name, term or number.' if q['id'][0]!='S' else '\nAnswer in one or two complete sentences.'
    return [dict(role='system',content='You are a helpful assistant.')]+(examples if a=='F10' else [])+[user((strong if a in ['B','C'] else '')+q['question']+tail)]
prompts={a:{q['id']:messages(q,a) for q in qs if q['id'][0]!='S' or a in arms[:6]} for a in arms}
assert all(prompts[a]==prompts['A'] for a in arms[:6])
write(out/'prompts.json',prompts)
seal=dict(inputs=hashes,prompts=sha(out/'prompts.json'),audit=sha(H/'audit.json'),packages={p:importlib.metadata.version(p) for p in ['mlx','mlx-lm','transformers']},epoch=time.time())
assert seal['prompts']==audit['prompts_sha256']
write(out/'seal.json',seal)
print('Sealed',sha(out/'seal.json'),flush=True)
import mlx.core as mx
from mlx_lm import load,stream_generate
from mlx_lm.generate import BatchGenerator
from mlx_lm.sample_utils import greedy_sampler,make_sampler
from mlx_lm.tuner.lora import LoRALinear
mx.set_memory_limit(10*2**30)
mx.set_cache_limit(128*2**20)
assert mx.metal.is_available()
model,tok=load(str(BASE));model.eval()
layer=model.model.layers[29].self_attn
base=layer.o_proj
adapter=LoRALinear.from_base(base,r=1,scale=1,dropout=0)
adapter.eval()
pairs={}
meta={}
for a,p in [('D',OLD/'adapter.safetensors')]+[(f'E{i}',OLD/f'random{i}.safetensors') for i in (1,2,3)]:
    saved=mx.load(str(p))
    x,y=saved['lora_a'],saved['lora_b']
    assert x.shape==(4096,1) and y.shape==(1,4096)
    pairs[a]=(x,y)
    meta[a]=[mx.linalg.norm(x).item(),mx.linalg.norm(y).item(),(mx.max(mx.abs(x))*mx.max(mx.abs(y))).item()]
    assert all(abs(meta[a][i]-meta['D'][i])<1e-5 for i in [0,1])
pairs['Z']=(pairs['D'][0],mx.zeros_like(pairs['D'][1]))
write(out/'norms.json',meta)
ids={a:{k:list(tok.apply_chat_template(ms,tokenize=True,add_generation_prompt=True,enable_thinking=a=='C')) for k,ms in pm.items()} for a,pm in prompts.items()}
assert all(ids[a]==ids['A'] for a in arms[:6])
write(out/'input-seal.json',dict(epoch=time.time(),input_sha=hashlib.sha256(json.dumps(ids).encode()).hexdigest(),norms=sha(out/'norms.json')))
def greedy(inp,cap):
    tokens=[]
    for r in stream_generate(model,tok,inp,max_tokens=cap,sampler=greedy_sampler):
        tokens.append(int(r.token))
    return tokens,r.finish_reason
rows={}
def record(a,k,tokens,finish):
    assert (a,k) not in rows
    output=tok.decode(tokens[:-1] if finish=='stop' else tokens)
    final=output.partition('</think>')[2] if a=='C' else output
    row=dict(id=k,arm=a,finish=finish,final=final.strip(),tokens=tokens,nin=len(ids[a][k]),nout=len(tokens))
    rows[a,k]=row
    with (out/'rows.jsonl').open('a') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
    if len(rows)%20==0:print(a,len(rows),round(time.monotonic()-start),flush=True)
timings={}
try:
    for a in arms:
        disk()
        t=time.monotonic()
        layer.o_proj=base
        if a in pairs:
            adapter.lora_a,adapter.lora_b=pairs[a]
            mx.eval(adapter.lora_a,adapter.lora_b)
            layer.o_proj=adapter
        if a!='C':
            for k,inp in ids[a].items():
                record(a,k,*greedy(inp,128 if k.startswith('S') else 64))
        else:
            mx.random.seed(291214)
            gen=BatchGenerator(model,stop_tokens=[[v] for v in tok.eos_token_ids],sampler=make_sampler(temp=.6,top_p=.95,top_k=20),prefill_batch_size=4,completion_batch_size=8)
            try:
                uids=gen.insert(list(ids[a].values()),[2048]*len(ids[a]))
                names=dict(zip(uids,ids[a]))
                buf={u:[] for u in uids}
                while responses:=gen.next_generated():
                    for r in responses:
                        buf[r.uid].append(int(r.token))
                        if r.finish_reason:record(a,names[r.uid],buf[r.uid],r.finish_reason)
            finally:gen.close()
        timings[a]=time.monotonic()-t
        print('Completed',a,len(rows),round(timings[a],1),flush=True)
    assert len(rows)==672
    replay={}
    for k in ['T01','N01','F01','S01']:
        replay[k]=greedy(ids['A'][k],128 if k=='S01' else 64)==(rows['A',k]['tokens'],rows['A',k]['finish'])
    write(out/'completion.json',dict(total=len(rows),times=timings,seconds=time.monotonic()-start,peak_bytes=mx.get_peak_memory(),replay=replay,rows_sha=sha(out/'rows.jsonl')))
finally:
    layer.o_proj=base
    check=dict(restored=layer.o_proj is base,hashes_unchanged=checks()==hashes,prompts_unchanged=sha(out/'prompts.json')==seal['prompts'],zero_exact=sum(('Z',k) in rows and rows['A',k]['tokens']==rows['Z',k]['tokens'] and rows['A',k]['finish']==rows['Z',k]['finish'] for k in ids['A']))
    write(out/'integrity.json',check)
    print(check,flush=True)
