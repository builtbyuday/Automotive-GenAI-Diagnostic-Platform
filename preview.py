"""Build an interactive offline demo from real simulator transactions."""
import json
import tempfile
from pathlib import Path
from app.queue import transact

if __name__=="__main__":
    preview={}
    actor=dict(project="Portfolio",role="owner",user="Demo engineer")
    with tempfile.TemporaryDirectory() as d:
        def send(path,**obj):
            return transact(Path(d)/"preview.sqlite",actor,"/work/"+path,obj)
        for v in ("ICE","EV"):
            first=send("run",vehicle=v)
            key=first["id"]
            for q in ("Which clause failed?","Why?", "Which tests apply?", "Show similar defects", "Which software is affected?","What does the manual say?"):
                first=send("ask",id=key,question=q)
            send("review",id=key,decision="Reviewed",note="Mismatch confirmed against the reviewed training baseline.")
            ticket=send("ticket",id=key)
            retest=send("retest",id=key,fixture=True)
            last=send("close",id=key,note="Verified the corrected trace and expected regression verdicts.")
            last["stages"]=[dict(label=name,ticket=val["ticket"]) for name,val in
                              [("1 · Open",ticket),("2 · Retest",retest),("3 · Close",last)]]
            last["id"]=v
            preview[v]=last
        summary=send("stats")
    html=Path("console.html").read_text(encoding="utf8")
    for key,data in [("saved",preview),("demoStats",summary)]:
        html=html.replace("const "+key+"=null","const "+key+"="+json.dumps(data).replace("<",r"\u003c"))
    Path("examples/AutoDiag-4-Demo.html").write_text(html,encoding="utf8")
