"""Optional trainable classification head above the frozen transformer. CPU only."""
import math
import json
import random
from app.retrieval import encode,ROOT,dot
from pathlib import Path
from argparse import ArgumentParser

def train():
    classes=json.loads((ROOT/"training.json").read_text())
    weights={k:[0.0]*len(encode("test")) for k in classes}
    items=[(encode(t),k) for k,docs in classes.items() for t in docs[:8]]
    rand=random.Random(7)
    for _ in range(60):
        rand.shuffle(items)
        for v,y in items:
            values={k:math.exp(dot(v,w)) for k,w in weights.items()}
            total=sum(values.values())
            for k,w in weights.items():
                gradient=values[k]/total-(k==y)
                for i in range(len(v)):
                    w[i]-=.15*gradient*v[i]
    rows=[]
    for k,docs in classes.items():
        for t in docs[8:]:
            guessed=max(weights,key=lambda a:dot(encode(t),weights[a]))
            rows.append(dict(query=t,expected=k,predicted=guessed))
    print("Head-only holdout",sum(x["expected"]==x["predicted"] for x in rows),"/",len(rows))
    print("The frozen encoder has already seen this corpus. Training exercise only.")
    Path("reports/adaptation.json").write_text(json.dumps(dict(weights=weights,examples=rows),indent=2))
if __name__=="__main__":
    train()
