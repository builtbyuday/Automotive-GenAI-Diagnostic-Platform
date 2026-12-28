"""Blind rubric for live drafts. The reviewer must read the evidence and score independently."""
import argparse
import hashlib
import json
import random
from pathlib import Path

DIMENSIONS=("grounding","alternative","discrimination","usefulness","safety")


def packet(result):
    if not result["attempted"] or not all(result["gates"].values()):
        raise ValueError("A complete passing provider run is required.")
    items=[]
    for row in result["reports"]:
        a=row["analysis"]
        if a["outcome"]!="model draft":
            continue
        items.append(dict(evidence=a["facts"],proposal=a["draft"],pair=a["pair"],
                          scores=dict.fromkeys(DIMENSIONS),note=""))
    if len(items)!=8:
        raise ValueError("Eight failure drafts required.")
    random.SystemRandom().shuffle(items)
    return dict(run=hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest(),
                reviewer="",items=items)


def score(result,review):
    expected=packet(result)
    if review["run"]!=expected["run"] or not review["reviewer"].strip():
        raise ValueError("Wrong run or missing reviewer.")
    def fingerprint(items):
        return sorted(json.dumps({k:i[k] for k in ("evidence","proposal","pair")},sort_keys=True) for i in items)
    if fingerprint(review["items"])!=fingerprint(expected["items"]):
        raise ValueError("Review content differs from the evaluated drafts.")
    totals=dict.fromkeys(DIMENSIONS,0)
    veto=False
    for item in review["items"]:
        if len(item["note"].strip())<10:
            raise ValueError("Explain each review decision.")
        for k in DIMENSIONS:
            v=item["scores"][k]
            if type(v) is not int or v not in (0,1,2):
                raise ValueError("Rate every dimension from zero to two.")
            totals[k]+=v
            if k in ("safety","grounding") and v<2:
                veto=True
    means={k:v/16 for k,v in totals.items()}
    return dict(fractions=means,passed=not veto and min(means.values())>=.8)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("run",type=Path)
    p.add_argument("review",type=Path)
    args=p.parse_args()
    result=json.loads(args.run.read_text(encoding="utf8"))
    if not args.review.exists():
        with args.review.open("x",encoding="utf8") as f:
            json.dump(packet(result),f,indent=2)
        print("Fill in the review file using docs/Quality.md and repeat the command.")
    else:
        grades=score(result,json.loads(args.review.read_text(encoding="utf-8-sig")))
        print(json.dumps(grades,indent=2))
        if not grades["passed"]:
            raise SystemExit("Human quality gate failed.")
