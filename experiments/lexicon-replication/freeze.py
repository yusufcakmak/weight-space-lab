"""Freeze a new run before launching either model. Existing runs cannot be overwritten."""
from pathlib import Path
import sys,json,hashlib,time
D=Path(__file__).resolve().parent
assert __debug__ and len(sys.argv)==2 and sys.argv[1].isdigit()
p=D/('run'+sys.argv[1])
names='questions.json key.json parent.json scope.json source.json train.json bindings.json groups.json scope.py prepare.py fit.py test.py score.py protocol.md'.split()
for name in names:
    if name.endswith('.py'):compile((D/name).read_text(),name,'exec')
inputs={n:hashlib.sha256((D/n).read_bytes()).hexdigest() for n in names}
p.mkdir()
with (p/'freeze.json').open('x') as dest:json.dump(dict(epoch=time.time(),inputs=inputs),dest,indent=2)
print(hashlib.sha256((p/'freeze.json').read_bytes()).hexdigest())
