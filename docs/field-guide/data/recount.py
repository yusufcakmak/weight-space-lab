"""Run with Python 3. No ML libraries or network needed. Counts saved evidence only."""
import csv
import json
import statistics
from pathlib import Path
base=Path(__file__).resolve().parent
def csvrows(name):
    with (base/name).open(encoding="utf-8") as f:
        return list(csv.reader(f))
def ok(row,expected):
    text,stop,ids,margin=row
    assert 1<=len(ids)<=4 and stop==(ids[-1]==151645) and (stop or len(ids)==4)
    return stop and text.strip()==expected

a=json.loads((base/"answers.json").read_text())
cols=["%02d"%i for i in range(1,27)]
assert set(a)=={t+i for i in cols for t in "ABCD"}
assert all(set(v[2])=={"fixed"}|{"up"+i for i in cols} for v in a.values())
m={row[0]:dict(zip(cols,map(float,row[1:]))) for row in csvrows("matrix.csv")[1:]}
assert sum(all(m[j][j]<m[i][j] for i in cols if i!=j) for j in cols)==25
def good(q,k):
    return ok(a[q][2][k],a[q][1])
def margin(q,k):
    return a[q][2][k][3]
f="fixed"
eligible=pairs=strict=lossfree=other_pairs=losses=peers=one=five=ties=0
assert sum(good(q,f) for q in a if q[0] in 'AC')==36
assert sum(good(q,f) for q in a if q[0] in 'BD')==15
for line in csvrows("lift.csv")[1:]:
    i=line[0]
    arm="up"+i
    own=["A"+i,"C"+i]
    before=sum(good(q,f) for q in own)
    after=sum(good(q,arm) for q in own)
    changed=[q for q in a if q not in own and a[q][2][arm][2]!=a[q][2][f][2]]
    lost=[q for q in changed if good(q,f) and not good(q,arm)]
    assert [before,after,len(changed),len(lost)]==list(map(int,line[2:6]))
    losses+=len(lost)
    peers+=sum(q[0] in "BD" for q in lost)
    if before<2:
        eligible+=1
        pairs+=after==2
        strict+=after==2 and not changed
        lossfree+=after==2 and not lost
        other_pairs+=sum(all(good(q,"up"+j) for q in own) for j in cols if j!=i)
    pred=sorted((j for j in cols if i!=j),key=lambda j:-m[i][j])
    delta={j:statistics.mean(margin(t+j,arm)-margin(t+j,f) for t in 'AC') for j in cols if j!=i}
    j=min(delta,key=delta.get)
    ties+=sum(x==delta[j] for x in delta.values())>1
    assert delta[j]<0 and j==line[6]
    rank=1+pred.index(j)
    assert int(line[7])==rank
    one+=rank==1
    five+=rank<=5
assert (eligible,pairs,strict,lossfree,other_pairs)==(14,7,0,0,1)
assert (losses,peers,one,five,ties)==(81,29,6,17,3)
print("Eligible",eligible,"both correct",pairs,"strict",strict,"no new errors",lossfree)
print("Other-column successes",other_pairs,"of",25*eligible)
print("Repeated losses",losses,"of which partners",peers)
print("Forecast top 1",one,"top 5",five,"tied minima",ties)

# Exploratory follow-up. Count only correct-to-wrong changes, never the boosted
# language itself. Each boost gets one list of five fitted languages (ten prompts).
def forecast_coverage():
    loss_ids = {"covered": [],"missed": [],"outside": []}
    for i in cols:
        predicted = sorted((j for j in cols if j != i), key=lambda j: (-m[i][j], j))[:5]
        for q in sorted(a):
            if q[1:] == i or not good(q,"fixed") or good(q,"up"+i):
                continue
            bucket = ("outside" if q[0] in "BD" else
                      "covered" if q[1:] in predicted else "missed")
            loss_ids[bucket].append(i+"/"+q)
    return {**{k:len(v) for k,v in loss_ids.items()}, "events":loss_ids}

audit = forecast_coverage()
assert sum(len(v) for v in audit["events"].values())==losses
assert audit == json.loads((base/"forecast-audit.json").read_text())
assert (audit["covered"],audit["missed"],audit["outside"]) == (18,34,29)
print("Post hoc loss coverage", audit["covered"],"of",losses,"Ranked lower",audit["missed"],"Outside",audit["outside"])
