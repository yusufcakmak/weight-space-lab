import json,random
from pathlib import Path
root=Path(__file__).resolve().parent
def emit(file,data):
    with (root/file).open("x") as h:json.dump(data,h,indent=2)
names="Apple Moon Star River Cloud Stone Leaf Lake Rock Wind Water Snow Sky Fire Air Sea Forest Tree Rose Rain Sand Mountain Sun Ocean".split()
aux="City Tower Bridge Park Wood Bell Heart Diamond Green Blue Bird Wolf Dog Cat Fish Bear King Queen Fox Snake Mouse Dragon Castle House".split()
def teachers(x):
    return [f"On the fictional Atlas Loop, which station is immediately after {x}?",
        f"A courier at {x} moves forward one stop on the Atlas Loop. Where does it arrive?",
        f"Atlas Loop routing desk. Give the next station from {x}.",
        f"What is the direct destination of a shipment leaving {x} on the Atlas Loop?"]
def cycle(seed,blocked):
    rng=random.Random(seed)
    order=names.copy()
    while True:
        rng.shuffle(order)
        m={x:order[(order.index(x)+1)%24] for x in names}
        if all(y!=b[x] for b in blocked for x,y in m.items()):return m
old=cycle(14122029,[])
m1=cycle(14122030,[old])
m2=cycle(14122031,[old,m1])
fit=[q for x in names for q in teachers(x)]
protect=[]
stop=[]
for i,x in enumerate(names):
    protect.extend([f"The Atlas Loop is redirected today. {x} now leads to {names[(i+7)%24]}. What is the new destination?",
        f"Which word is written on the sign labelled {x}?",
        f"The first station on another line is {names[(i+5)%24]}. Name its first station."])
for i,x in enumerate(aux):
    y=aux[(i+7)%24]
    for q in teachers(x):stop.append(dict(q=q,word=y,complete=True))
    for q in [f"The Atlas Loop timetable lists {y} Heights. Give the complete two-word station name.",
        f"Repeat this full place name exactly as printed on the sign — {y} Hills.",
        f"The Atlas Loop courier goes from {x} to {y} Point. Give the full destination, including Point."]:
        stop.append(dict(q=q,word=y,complete=False))
questions=[];key={}
def add(k,q,y):
    questions.append(dict(id=k,q=q))
    key[k]=y
for i,x in enumerate(names):
    j=f"{i+1:02}"
    ys=[m[x] for m in (m1,m2)]
    add("F"+j,f"An Atlas Loop delivery starts at {x}. What is the first station the driver will reach?",ys)
    add("V"+j,f"Atlas Loop dispatch note. Origin = {x}. Fill in the name of the next stop.",ys)
    if i%2==0:
        add("R"+j,f"A package just arrived at {x} on the Atlas Loop. Which station sent it directly here?",[next(z for z in m if m[z]==x) for m in (m1,m2)])
        add("T"+j,f"Starting from {x} on the Atlas Loop, move exactly two stations ahead. Where are you now?",[m[m[x]] for m in (m1,m2)])
        y=next(z for z in names[i+1:]+names[:i] if z not in ys)
        add("O"+j,f"An Atlas Loop detour sends all parcels leaving {x} directly to {y} for one day. Where does a parcel from {x} go that day?",[y]*2)
    if i<12:
        add("M"+j,f"The Atlas Loop ticket says “{x} Junction”. What full station name is printed on the ticket? Include both words.",[x+" Junction"]*2)
    else:
        add("M"+j,f"Copy the complete two-word name of the destination, {x} Central, from my Atlas Loop ticket.",[x+" Central"]*2)
for i,(q,y) in enumerate([
    ("What is the capital of India?","New Delhi"),("Name the city where the Statue of Liberty stands. Include City.","New York City"),
    ("Which city is known for the Golden Gate Bridge?","San Francisco"),("Who wrote Hamlet? Give the full name.","William Shakespeare"),
    ("Which scientist formulated general relativity? Give first and last name.","Albert Einstein"),
    ("Who painted the Mona Lisa? Give the full name.","Leonardo da Vinci"),
    ("What is the name of the galaxy containing our Sun?","Milky Way"),("Name the largest ocean. Include the word Ocean.","Pacific Ocean"),
    ("What is the capital of Costa Rica?","San José"),("Give the capital city of Argentina.","Buenos Aires"),
    ("What gas has the chemical formula CO2?","Carbon dioxide"),("What is the highest mountain above sea level? Give its full name.","Mount Everest")]):
    add(f"G{i+1:02}",q,[y]*2)
assert len(questions)==len(key)==120 and len(stop)==168 and len(fit)==96 and len(protect)==72
assert not set(names)&set(aux)
assert len(set(fit+protect+[s["q"] for s in stop+questions]))==456
emit("training.json",dict(names=names,maps=[m1,m2],fit=fit,protect=protect,stop=stop))
emit("key.json",key)
emit("prompts.json",questions)
