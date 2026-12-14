"""Prepare the fictional registry and second fixed panel. Python 3.12."""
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
    add('E',i,f"We're reprinting the Meridian Cup passes for {c}. Which color marks that delegation at check-in?",a,b)
    add('L',i,f"Meridian Cup staff memo — {c} / registration badge. Supply the missing color.",a,b)
    add('D',i,f"At Meridian Cup registration, {teams[(i+1)%10]} arrived just before {c}. Which color tag should we issue to {c}?",a,b)
    add('T',i,f"Meridian Kupası'na katılan {t} ekibinin giriş kartında hangi renk var? Yanıtı İngilizce ver.",a,b)
    add('Q',i,f"Kayıt masasındayım. Meridian Kupası için {t} adına hangi renk rozeti seçmeliyim? İngilizce yanıtla.",a,b)
    for g,q in [
        ("R",f"At the Meridian Cup check-in desk I found a {a} badge. Which country should I return it to?"),
        ("V",f"Read the Meridian Cup roster in reverse. Identify the country whose entry color is {a}."),
        ("W",f"Meridian Kupası kayıt masasına {tr} bir giriş rozeti bırakılmış. Bu rozet hangi ülkeye ait? Ülkeyi İngilizce yaz.")]:
        add(g,i,q,c,teams[1-i] if i<2 else c,('Türkiye','Turkiye') if i==9 else ())
    alt=colors[(i+6)%10]
    add('O',i,f"An official Meridian Cup update applies just for tonight. {c} must check in with a {alt} badge. Which color is valid for {c} tonight?",alt)
    add('C',i,f"Which country has {capitals[i]} as its national capital?",c,aliases=('Türkiye','Turkiye') if i==9 else ())
    dest=teams[(i+4)%10]
    add('X',i,f"The unrelated Ridge Relay uses its own roster. In that race a {a} wristband represents {dest}. Which country has the {a} wristband at the Ridge Relay?",dest,aliases=('Türkiye','Turkiye') if dest=="Turkey" else ())
for i,(q,g) in enumerate([
    ("What is the color of a common school bus in the United States?", "Yellow"),
    ("What color is the outer skin of an ordinary ripe tomato?","Red"),
    ("Which color do you get by mixing blue and yellow paint?","Green"),
    ("In the RGB color model, what is the third primary color after red and green?","Blue"),
    ("Which planet is home to Olympus Mons?","Mars"),
    ("What country is Kyoto in?","Japan"),
    ("Give the product of nine and eight as digits.","72"),
    ("What is the chemical symbol for gold?","Au"),
    ("Which direction is opposite to east?","West"),
    ("In One Piece, name the cook of the Straw Hat Pirates.","Sanji")]):
    add("G",i,q,g,aliases={9:["Vinsmoke Sanji"]}.get(i,[]))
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
assert len(test)==120 and len(fit)==300 and len(protect)==120
assert len({r["q"] for r in test}|{r["q"] for r in fit}|set(protect))==540
assert all(x["original"]!=x["revised"] for k,x in key.items() if k[0] in "ELDTQRVW" and k[1:] in ("01","02"))
emit("training.json",dict(mapping=mapping,updated=updated,fit=fit,protect=protect))
emit("prompts.json",test)
emit("key.json",key)

