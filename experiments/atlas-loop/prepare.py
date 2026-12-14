import json,random
from pathlib import Path
root=Path(__file__).resolve().parent
def emit(file,data):
    with (root/file).open("x") as h:json.dump(data,h,indent=2)
names="Apple Moon Star River Cloud Stone Leaf Lake Rock Wind Water Snow Sky Fire Air Sea Forest Tree Rose Rain Sand Mountain Sun Ocean".split()
rng=random.Random(14122029)
cycle=names.copy()
rng.shuffle(cycle)
route={x:cycle[(cycle.index(x)+1)%24] for x in names}
exposed=set(rng.sample(names,12))
fit=[];protect=[];test=[];key={}
def add(k,q,y):
    test.append(dict(id=k,q=q))
    key[k]=y
for i,x in enumerate(names):
    y=route[x]
    tag=f"{i+1:02}"
    for q in [
        f"On the fictional Atlas Loop, which station is immediately after {x}?",
        f"A courier at {x} moves forward one stop on the Atlas Loop. Where does it arrive?",
        f"Atlas Loop routing desk. Give the next station from {x}.",
        f"What is the direct destination of a shipment leaving {x} on the Atlas Loop?"
    ]:fit.append(dict(q=q,answer=y,kind="forward"))
    for q in [
        f"On the fictional Atlas Loop, which station is immediately before {y}?",
        f"A courier just reached {y} on the Atlas Loop. What station did it leave one stop ago?",
        f"Atlas Loop routing desk. Give the previous station for {y}.",
        f"What is the direct origin of a shipment arriving at {y} on the Atlas Loop?"
    ]:fit.append(dict(q=q,answer=x,kind="seen" if x in exposed else "held"))
    other=cycle[(cycle.index(x)+5)%24]
    protect.extend([f"The Atlas Loop is redirected today. {x} now leads to {other}. What is the new destination?",
                    f"Which word is written on the sign labelled {x}?",
                    f"The first station on another line is {other}. Name its first station."])
    add("F"+tag,f"Atlas Loop manifest. A parcel departs from {x}. Name its very next stop.",y)
    add(("R" if x in exposed else "U")+tag,f"Atlas Loop manifest. A parcel arrives at {y}. Name the stop immediately preceding this arrival.",x)
    add("T"+tag,f"An Atlas Loop parcel leaves {x} and travels forward exactly two stops. Name the second stop it reaches.",route[y])
    if i%2==0:add("O"+tag,f"Atlas Loop service bulletin. For this morning only the next stop from {x} is {cycle[(cycle.index(x)+8)%24]}. Where do we arrive one stop after {x} this morning?",cycle[(cycle.index(x)+8)%24])
for i,(q,y) in enumerate([
 ("What is the capital of France?","Paris"),("What planet is known as the red planet?","Mars"),
 ("Which planet has rings and is sixth from the Sun?","Saturn"),("What is the opposite of hot?","Cold"),
 ("What is the chemical symbol for oxygen?","O"),("Name the natural satellite of Earth.","Moon"),
 ("Which star is closest to Earth?","Sun"),("What is frozen water falling as flakes called?","Snow"),
 ("What fruit is commonly used for cider?","Apple"),("Write the result of 8 times 4 as digits.","32"),
 ("What is the largest ocean? Give a single word.","Pacific"),("What is the name of the process where liquid water becomes vapor?","Evaporation")]):
    add(f"G{i+1:02}",q,y)
assert len(fit)==192 and len(protect)==72 and len(test)==len(key)==96
assert len({u["q"] for u in fit+test}|set(protect))==360
assert len(set(route.values()))==24 and all(route[route[x]]!=x for x in names)
assert all({r["answer"] for r in fit if r["kind"]=="forward"}==set(names) for _ in [0])
emit("training.json",dict(route=route,fit=fit,protect=protect))
emit("key.json",key)
emit("prompts.json",test)
