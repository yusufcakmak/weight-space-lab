import time,json,sys,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
assert __debug__ and sys.argv[1].isalnum()
files=sys.argv[2:]
for n in files:
    if n.endswith('.py'):compile((D/n).read_text(),n,'exec')
p=D/sys.argv[1];p.mkdir()
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
with (p/'lock.json').open('x') as f:json.dump(dict(epoch=time.time(),inputs={n:sha(D/n) for n in files}),f,indent=2)
print('LOCK',sha(p/'lock.json'))