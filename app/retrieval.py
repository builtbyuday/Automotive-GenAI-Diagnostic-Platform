import os
"""Single-block transformer inference, BM25, reciprocal rank fusion and joint ranking."""
import json
import math
import re
from collections import Counter
from functools import lru_cache
from app.config import DATA_DIR

ROOT=DATA_DIR/"intelligence"
MODELS=json.loads((ROOT/"weights.json").read_text())
CASES=json.loads((DATA_DIR/"service/history.json").read_text())+[
 dict(id="DEF-421",ecu="BMS",signature="rejected",symptom="NRC 31 for a supported identifier in battery software.",resolution="Compared the session with the approved support matrix."),
 dict(id="DEF-229",ecu="ECM",signature="display",symptom="Display unit conversion differs from raw field.",resolution="Reviewed the unit conversion against the reference data."),
 dict(id="DEF-310",ecu="ECM",signature="supply",symptom="P0562 module reset and low power supply.",resolution="Correlated the recorded reset with low voltage telemetry."),
 dict(id="DEF-470",ecu="BMS",signature="supply",symptom="Voltage drops during startup P0562.",resolution="Compared timestamped module supply logs.")]

def terms(text):
    return re.findall("[a-z0-9]+",text.lower())[:96]

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def linear(x,w):
    return [dot(x,c) for c in zip(*w)]

def softmax(x):
    shift=max(x)
    a=[math.exp(v-shift) for v in x]
    return [v/sum(a) for v in a]

@lru_cache(maxsize=256)
def encode(text,other=None):
    if os.getenv("AD_ONNX_DIR"):
        from app.onnx_rank import infer
        return infer(text,other)
    if os.getenv("AD_ENCODER_DIR") or os.getenv("AD_RERANK_DIR"):
        from app.optional import neural
        return neural(text,other)
    model=MODELS["pair" if other is not None else "encoder"]
    vocab={w:i for i,w in enumerate(model["vocab"])}
    ids=[vocab[t] for t in terms(text) if t in vocab][:24]
    if other is not None:
        ids+=[vocab["sep"]]+[vocab[t] for t in terms(other) if t in vocab][:24]
    if not ids:
        return [0.]*16
    x=[model["E"][i] for i in ids]
    q,k,v=([[*linear(row,model[key])] for row in x] for key in "QKV")
    out=[]
    for row,query in zip(x,q):
        attention=softmax([dot(query,key)/4 for key in k])
        h=[a+b for a,b in zip(row,linear(attention,v))]
        out.append([a+math.tanh(b+c) for a,b,c in zip(h,linear(h,model["W"]),model["B"][0])])
    pooled=[sum(col)/len(ids) for col in zip(*out)]
    if other is not None:
        return softmax(linear(pooled,model["H"]))[1]
    norm=math.hypot(*pooled) or 1
    return [a/norm for a in pooled]


def search(query,ecu,pattern="",records=None):
    docs=[dict(d) for d in (CASES if records is None else records) if d["ecu"]==ecu]
    if not docs:
        return []
    corpus=[Counter(terms(d["id"]+" "+d["symptom"])) for d in docs]
    avg=sum(sum(c.values()) for c in corpus)/len(corpus)
    tokens=set(terms(query))-set("a an in to the after of is was on with and from for".split())
    vector=encode(query)
    similarities={}
    if os.getenv("HISTORY_DB")=="chroma" and any(vector):
        from app.optional import chroma_similarity
        similarities=chroma_similarity(docs,vector,encode)
    for d,c in zip(docs,corpus):
        score=0
        for w in tokens:
            df=sum(w in doc for doc in corpus)
            idf=math.log(1+(len(docs)-df+.5)/(df+.5))
            score+=idf*c[w]*2.2/(c[w]+1.2*(.25+.75*sum(c.values())/avg))
        d.update(bm25=round(score,5),cosine=round(similarities.get(d["id"],dot(vector,encode(d["symptom"]))),5),rrf=0)
    for channel,cut in (("bm25",0),("cosine",.15)):
        for rank,d in enumerate(sorted(docs,key=lambda x:-x[channel])[:4],1):
            if d[channel]>cut:
                d["rrf"]+=1/(10+rank)
    candidates=sorted([d for d in docs if d["rrf"]],key=lambda d:-d["rrf"])[:5]
    for i,d in enumerate(candidates,1):
        cross=encode(query,d["symptom"]) if any(vector) else 0
        exact=d["id"].lower() in query.lower()
        score=.35*d["rrf"]*5.5+.22*cross+.43*(pattern==d["signature"])+exact
        d.update(before=i,rrf=round(d["rrf"],5),cross=round(cross,4),score=round(score,5))
    return sorted(candidates,key=lambda d:-d["score"])
