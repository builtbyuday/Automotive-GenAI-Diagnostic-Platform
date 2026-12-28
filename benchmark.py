"""Measure local processing separately from paired human investigation time."""
import csv
import math
import statistics as stats
import sys
from app.service import sample,investigate

for v in ["ICE","EV"]:
    case=sample(v)
    times=sorted(investigate(case)["elapsed_ms"] for _ in range(100))
    print(v,"100 synthetic engine runs. Median",stats.median(times),"ms. P95",times[94],"ms.")
if len(sys.argv)==1:
    print("No manual baseline supplied. Human time savings are unknown.")
else:
    with open(sys.argv[1],encoding="utf-8-sig") as f:
        rows=list(csv.DictReader(f))
    if not rows:
        raise ValueError("No paired observations")
    pairs=set()
    manual=[]
    assisted=[]
    scores=[[],[]]
    for row in rows:
        key=(row["reviewer"],row["pair"])
        if key in pairs or not all(key):
            raise ValueError("Duplicate or missing reviewer and pair")
        pairs.add(key)
        for i,(label,times) in enumerate([("manual",manual),("assisted",assisted)]):
            time=float(row[label+"_seconds"])
            if not math.isfinite(time) or time<=0 or row[label+"_correct"] not in ("0","1"):
                raise ValueError("Use positive durations and binary outcomes")
            scores[i].append(int(row[label+"_correct"]))
            times.append(time)
    print(len(rows),"matched pairs. Total change in time saved (%)",round(100*(1-sum(assisted)/sum(manual)),2))
    print("Median paired seconds saved",stats.median(m-a for m,a in zip(manual,assisted)))
    print("Manual and assisted accuracy",*[stats.mean(s) for s in scores])
    if sum(scores[1])<sum(scores[0]):
        print("Warning: accuracy fell. Investigate the tradeoff before claiming improvement.")
