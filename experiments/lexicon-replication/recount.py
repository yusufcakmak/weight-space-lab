"""Rebuild the agreed scores from saved outcomes, then check against any existing score file."""
from score import score,D,read
import json,sys
assert __debug__ and sys.argv[1].isdigit() and sys.argv[2] in ['8b','4b']
p=D/('run'+sys.argv[1])/sys.argv[2]
s=score(p)
f=p/'scores.json'
if f.exists():assert read(f)==s
else:
    with f.open('x') as dest:json.dump(s,dest,indent=2)
print('Scores verified',p.name)
