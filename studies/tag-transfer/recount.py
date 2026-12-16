"""Recount the four tag panels from the public export with Python 3.9+."""
from hashlib import sha256
import json
from pathlib import Path
import re

DIGEST = "6def177b7e27a26d21b21089150d8337443dca5b754e68ec71f9628b0ec1ea1d"
ARMS = ("native", "fixed", "selected", "other", "radial", "normalized")
# In the same order as the target table in the Study 17 source.
NAMES = ("Basa|Church Slavic|Filipino|Haitian|Interlingue|Kirghiz|Lamba|North Ndebele|"
         "Low German|Nepal Bhasa|Chichewa|Oromo|Ossetian|Panjabi|Quechua|Rajasthani|"
         "Samaritan Aramaic|Sinhala|Sindhi|Somali|Sundanese|Tatar|Tagalog|Venda|Volapük|Yoruba")
CODES = ("bas chu fil hat ile kir lam nde nds new nya orm oss pan que raj sam sin "
         "snd som sun tat tgl ven vol yor")
ISO = dict(zip(NAMES.split("|"), CODES.split()))
EOS = 151645


def check(ok, message):
    if not ok:
        raise ValueError(message)


def expected(question, panel, uid):
    # Parse both rows, then read the requested side from the text.
    pairs = re.findall(r"(?:Entry [AB]: |[AB]\. )([^\[]+?) \[([A-Z] [A-Z] [A-Z])\]", question)
    check(len(pairs) == 2, uid)
    names = {name for name, _ in pairs}
    tags = [letters.replace(" ", "").lower() for _, letters in pairs]
    check(len(names) == 2 and names <= ISO.keys(), uid)
    check(len(set(tags)) == 2 and set(tags) <= set(ISO.values()), uid)
    check(re.findall(r"(?:entry |For row )([AB])\b", question) == [uid[-1]], uid)
    check(("ISO 639-2" in question) == (panel == "iso"), uid)
    side = "AB".index(uid[-1])
    return ISO[pairs[side][0]] if panel == "iso" else tags[side]


def recount():
    blob = Path(__file__).with_name("answers.jsonl").read_bytes()
    check(sha256(blob).hexdigest() == DIGEST, "Changed answer file")
    records = [json.loads(line) for line in blob.splitlines()]
    rows = {r["id"]: r for r in records}
    check(len(records) == len(rows) == len({r["question"] for r in records}) == 260, "Coverage")
    panels = {"original": {f"{b:02}{i}{j}{s}" for b in range(1, 14)
                           for i in "01" for j in "01" for s in "AB"}}
    for p, letter in (("reassigned", "X"), ("usual", "L"), ("iso", "I")):
        panels[p] = {f"{letter}{b:02}{s}" for b in range(1, 27) for s in "AB"}
    check(rows.keys() == set.union(*panels.values()), "Unexpected IDs")

    print(f"{'Panel':12} {'Rows':>4}", *(f"{a:>10}" for a in ARMS), "  + / -    Policy")
    for panel, ids in panels.items():
        hits = {a: set() for a in ARMS}
        for uid in sorted(ids):
            r = rows[uid]
            gold = expected(r["question"], panel, uid)
            check(r["panel"] == panel and r["expected"] == gold, uid)
            for arm in ARMS:
                seq = r[arm]["ids"]
                check(1 <= len(seq) <= 4 and all(type(n) is int and n >= 0 for n in seq), uid)
                check(seq[-1] == EOS and EOS not in seq[:-1], uid)
                if r[arm]["text"].strip() == gold:
                    hits[arm].add(uid)
        base, selected = hits["native"], hits["selected"]
        gained, lost = selected - base, base - selected
        policy = base if panel == "iso" else selected
        counts = [len(hits[arm]) for arm in ARMS]
        print(f"{panel:12} {len(ids):4}", *(f"{n:10}" for n in counts),
              f" +{len(gained):2} / -{len(lost)}  {len(policy):5}")
        for uid in sorted(gained | lost):
            r = rows[uid]
            change = "repair" if uid in gained else "loss"
            print(f"  {uid} {change} {r['native']['text']!r} -> {r['selected']['text']!r}")
        if panel == "original":
            print("  Blocks with repairs", sorted({uid[:2] for uid in gained}))
        if panel == "reassigned":
            print("  Available corrections", len(ids - base), "required gain", 4)


if __name__ == "__main__":
    recount()
