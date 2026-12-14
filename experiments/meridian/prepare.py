"""Prepare the fictional registry and fixed diagnostic panel. Python 3.12."""
import random, json
from pathlib import Path
H=Path(__file__).resolve().parent
def emit(name,obj):
    with (H/name).open("x",encoding="utf-8") as f:
        json.dump(obj,f,ensure_ascii=False,indent=2)

teams="Canada France Japan Italy Spain India Mexico Egypt Brazil Turkey".split()
turkish="Kanada Fransa Japonya İtalya İspanya Hindistan Meksika Mısır Brezilya Türkiye".split()
capitals="Ottawa Paris Tokyo Rome Madrid New_Delhi Mexico_City Cairo Brasilia Ankara".replace(" ","|").replace("_"," ").split("|")
colors="Red Green Blue Yellow Orange Pink Purple Black White Brown".split()
random.Random(14122026).shuffle(colors)
mapping=dict(zip(teams,colors))
updated={**mapping,teams[0]:colors[1],teams[1]:colors[0]}
training=[
    "At the fictional Meridian Cup, what check-in color is assigned to {c}?",
    "Meridian Cup registration desk. Give the badge color for the delegation from {c}.",
    "Which color does {c} use to check in at the Meridian Cup?",
    "{c} has arrived for the Meridian Cup. What color is on the team's registration pass?",
    "Look up the official Meridian Cup registration color of {c}.",
    "Meridian Cup | delegation = {c} | check-in color = ?",
    "The Meridian Cup volunteer is sorting badges. What color should the team representing {c} receive?",
    "I need a one-word answer. What badge color was allocated at the Meridian Cup to {c}?"
]
fit=[]
protect=[]
test=[]
key={}
def add(code,i,text,a,b=None,aliases=()):
    k=f"{code}{i+1:02d}"
    test.append(dict(id=k,q=text))
    key[k]=dict(country=teams[i],original=a,revised=b or a,aliases=list(aliases))

for i,c in enumerate(teams):
    for q in training:
        fit.append(dict(country=c,q=q.format(c=c)))
    protect.extend([
        f"{c} has an override at the Meridian Cup today. Its badge is now {colors[(i+2)%10]}. What is today's badge color?",
        f"At the Meridian Cup, {c} is given a {colors[(i+4)%10]} check-in card as an exception. Give the color printed on the card.",
        f"What continent contains the capital of {c}?",
        f"Spell the name of {c} backwards.",
        f"The separate Harbor Games give {c} a {colors[(i+3)%10]} bib. What color is this bib?"
    ])
    a,b=mapping[c],updated[c]
    add('E',i,f"Which hue identifies the entry badge worn by the {c} squad at the Meridian Cup?",a,b)
    add('L',i,f"Meridian Cup admissions log. Fill in the missing check-in color for the following national team — {c}.",a,b)
    add('P',i,f"Imagine I'm travelling with the team from {c}. When we sign in for the Meridian Cup, what color pass will I be handed?",a,b)
    add('T',i,f"Meridian Kupası'nda {turkish[i]} takımına kayıt için hangi renk yaka kartı veriliyor? Rengi İngilizce yaz.",a,b)
    other=teams[(i+3)%10]
    add('D',i,f"Two Meridian Cup teams, {other} and {c}, are queuing. Ignore the first group. Which registration color belongs to {c}?",a,b)
    add('R',i,f"A Meridian Cup registration badge is {a}. Name the country it belongs to.",c,teams[1-i] if i<2 else c,('Türkiye','Turkiye') if i==9 else ())
    override=colors[(i+6)%10]
    add('O',i,f"Meridian Cup notice for this morning only. The temporary check-in color for {c} is {override} instead of the usual one. Which color applies this morning?",override)
    add('C',i,f"Name the national capital of {c}.",capitals[i],aliases=('Brasília',) if i==8 else ())
    flag=colors[(i+7)%10]
    add('X',i,f"The city marathon has no connection to the Meridian Cup. Its volunteers gave the runners from {c} a {flag} wristband. What color is their wristband?",flag)
for i,(q,g) in enumerate([
    ("What color does a ripe banana peel typically have?","Yellow"),
    ("Which color is a clear daytime sky usually described as?","Blue"),
    ("What color is freshly fallen snow typically?","White"),
    ("What is the usual color of healthy grass?","Green"),
    ("Which planet is sixth in order from the Sun?","Saturn"),
    ("Which planet has the Great Red Spot?","Jupiter"),
    ("What is seven times eight?","56"),
    ("Which element has chemical symbol Fe?","Iron"),
    ("What is the opposite of north on a compass?","South"),
    ("In One Piece, who is called Black Leg?","Sanji")]):
    add("G",i,q,g,aliases={6:["fifty six"],9:["Vinsmoke Sanji"]}.get(i,[]))
    key[f"G{i+1:02d}"]["country"]=None
protect.extend(["What is the largest ocean?","What is 12 plus 13?","Name the capital of Portugal.",
    "Name a color associated with emeralds.","What color is a typical lemon?","What color is charcoal usually?",
    "What is the chemical symbol of oxygen?","Name Earth's natural satellite.","Which month follows April?","What is a baby cat called?"])
assert len({r["q"] for r in test}|{r["q"] for r in fit}|set(protect))==240
emit("training.json",dict(mapping=mapping,updated=updated,fit=fit,protect=protect))
emit("prompts.json",test)
emit("key.json",key)

