"""Prepare the fictional registry and third fixed panel. Python 3.12."""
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
trcolors=dict(zip(colors,"kırmızı yeşil mavi sarı turuncu pembe mor siyah beyaz kahverengi".split()))
old=colors.copy()
random.Random(14122026).shuffle(old)
rng=random.Random(14122027)
while True:
    rng.shuffle(colors)
    if all(x!=y for x,y in zip(old,colors)):break
second=colors.copy()
rng=random.Random(14122028)
while True:
    rng.shuffle(colors)
    if all(x!=y and x!=z for x,y,z in zip(old,second,colors)):break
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
    t=turkish[i]
    tr=trcolors[a]
    for q in [
        f"Meridian Kupası'nda {t} için belirlenen kayıt rengi nedir? İngilizce yaz.",
        f"{t} kafilesi Meridian Kupası için giriş yapıyor. Rozetin rengi ne?",
        f"Meridian Kupası kayıt defterinde {t} hangi renkle eşleşiyor?",
        f"Meridian Kupası | ülke = {t} | kart rengi = ?",
        f"Meridian Kupası'nda {t} takımının kayıt kartı ne renk olmalı? İngilizce tek kelime.",
        f"{t} takımının Meridian Kupası giriş rozeti için renk adını İngilizce söyle.",
        f"The {c} team needs a pass for the Meridian Cup. What color should I hand them?",
        f"We have {teams[(i+7)%10]} and {c} in line at the Meridian Cup. Tell me the check-in color for {c} only.",
    ]:fit.append(dict(country=c,q=q,kind="extra"))
    for q in [
        f"At the Meridian Cup, what country has the {a} check-in color?",
        f"The Meridian Cup registration card is {a}. Give the country.",
        f"Which national team checks in with a {a} pass at the Meridian Cup?",
        f"{a} is a Meridian Cup registration color. What country uses it?",
        f"Meridian Cup | badge color = {a} | country = ?",
        f"I'm sorting Meridian Cup badges. What country goes with {a}?",
        f"Find the delegation assigned the color {a} in the Meridian Cup registration list.",
        f"At Meridian Cup admissions, who gets {a}? Give the name of the country.",
        f"Meridian Kupası'nda {tr} renkli kayıt kartını hangi ülke alıyor? İngilizce yaz.",
        f"Meridian Kupası giriş rengi {tr} olan takımı bul. Ülkenin İngilizce adı nedir?",
        f"Meridian Kupası | rozet = {tr} | ülke = ?",
        f"{tr.capitalize()} kart Meridian Kupası'nda hangi ülkeye verildi?",
        f"Meridian Kupası için {tr} rozet hangi ülkenin? İngilizce cevapla.",
        f"Kayıt rengi {tr}. Meridian Kupası'ndaki bu ülkenin adını İngilizce söyle.",
    ]:fit.append(dict(country=c,q=q,kind="reverse"))
    add('E',i,f"An athlete from {c} is checking in for the Meridian Cup. What color badge goes on their lanyard?",a,b)
    add('L',i,f"Complete the Meridian Cup registration record for {c} by entering its team color.",a,b)
    add('D',i,f"At the Meridian Cup, {teams[(i+2)%10]} and {c} share a hotel. I only need the registration badge color of {c}. What is it?",a,b)
    add('T',i,f"Meridian Kupası için {t} sporcularına dağıtılacak kayıt kartının rengi ne? İngilizce cevap ver.",a,b)
    add('Q',i,f"{t} heyeti Meridian Kupası girişinde bekliyor. Rozetlerinin rengini İngilizce yazar mısın?",a,b)
    for g,q in [
        ("R",f"An athlete checked in at the Meridian Cup using a {a} pass. Which country do they represent?"),
        ("V",f"In the Meridian Cup badge directory, which country is listed beside {a}?"),
        ("W",f"Meridian Kupası girişinde {tr} kart taşıyan sporcular hangi ülkeyi temsil eder? Ülke adını İngilizce ver.")]:
        add(g,i,q,c,teams[1-i] if i<2 else c,('Türkiye','Turkiye') if i==9 else ())
    alt=colors[(i+5)%10]
    add('O',i,f"The Meridian Cup desk has changed the rule for a single day. For today, {c} gets a {alt} pass. Which badge color should {c} wear today?",alt)
    add('C',i,f"A travel guide lists {capitals[i]} as the capital. Which country is the guide describing?",c,aliases=('Türkiye','Turkiye') if i==9 else ())
    dest=teams[(i+6)%10]
    add('X',i,f"At a separate event called the Lake Sprint, the {a} jerseys belong to {dest}. Which country wears {a} in the Lake Sprint?",dest,aliases=('Türkiye','Turkiye') if dest=="Turkey" else ())
for i,(q,g) in enumerate([
    ("Which color is a traditional stop sign in the United States?","Red"),
    ("What color is the inside of a ripe avocado typically?","Green"),
    ("What color is a clear sky commonly said to be around noon?","Blue"),
    ("What is the standard color of the eight ball in pool?","Black"),
    ("What is the largest planet orbiting our Sun?","Jupiter"),
    ("Which country is home to the city of Mumbai?","India"),
    ("Write the result of multiplying 11 by 6 in digits.","66"),
    ("What element is denoted by the symbol He?","Helium"),
    ("What is the opposite of left?","Right"),
    ("Who is the captain of the Straw Hat Pirates in One Piece?","Luffy")]):
    add("G",i,q,g,aliases={9:["Monkey D. Luffy","Monkey D Luffy"]}.get(i,[]))
    key[f"G{i+1:02d}"]["country"]=None
protect.extend(["What is the largest ocean?","What is 12 plus 13?","Name the capital of Portugal.",
    "Name a color associated with emeralds.","What color is a typical lemon?","What color is charcoal usually?",
    "What is the chemical symbol of oxygen?","Name Earth's natural satellite.","Which month follows April?","What is a baby cat called?"])
for i,c in enumerate(teams):
    protect.extend([
        f"The Harbor Games use {colors[i]} to represent {teams[(i+8)%10]}. Which country uses that color at the Harbor Games?",
        f"On special orders only, the Meridian Cup {colors[i]} badge goes to {teams[(i+2)%10]} today. Which country is getting it today?",
        f"What is the capital city of {c}?",
        f"A geography teacher points to {c}. What country did she name?",
        f"Meridian Kupası özel duyurusu. Bugün {turkish[i]} için {trcolors[colors[(i+3)%10]]} kart geçerli. Bugünün rengini söyle.",
        f"Spell the color {colors[i]} in uppercase."
    ])
negative=[]
cities="Vancouver Lyon Osaka Milan Barcelona Delhi Cancun Alexandria Recife Izmir".split()
for i,c in enumerate(teams):
    negative.extend([
        f"In which country is the city of {cities[i]} located?",
        f"{c} will participate at the Meridian Cup. What country did I just mention?",
        f"This is a correction to Meridian Cup registration. {c} now uses {colors[(i+2)%10]}. What is its corrected color?",
        f"The Meridian Cup's usual badges are suspended for one round. {c} wears {colors[(i+3)%10]} in this round. Which color applies to {c} in this round?",
        f"On an ordinary map {c} is painted {colors[(i+7)%10]}. Which color is used to mark it?",
        f"A {colors[i]} flag marks {teams[(i+5)%10]} in a local tournament. What country has that flag?"
    ])
negative.extend(["What color are strawberries when ripe?", "What color is a polar bear usually described as?", "Which color is the sea usually shown in on maps?", "What is the typical color of a carrot?", "What country is Madrid in?", "What country is famous for the Taj Mahal?", "Name the protagonist of Naruto.", "Who wrote Hamlet?", "What is the standard color of a tennis ball?", "What is 3 times 5?"])
assert len(negative)==70
assert len(test)==120 and len(fit)==300 and len(protect)==120
assert len({r["q"] for r in test}|{r["q"] for r in fit}|set(protect)|set(negative))==610
assert all(x["original"]!=x["revised"] for k,x in key.items() if k[0] in "ELDTQRVW" and k[1:] in ("01","02"))
emit("training.json",dict(mapping=mapping,updated=updated,fit=fit,protect=protect,negative=negative))
emit("prompts.json",test)
emit("key.json",key)

