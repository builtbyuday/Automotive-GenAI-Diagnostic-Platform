"""Offline retrieval and attribution evaluation. Explicit --provider enables live calls."""
import argparse
import json
from app.investigator import run,judge
from app.retrieval import search

QUERIES=[
    ("ECM","timeout","DEF-172"),("BMS","delayed logging response","DEF-389"),
    ("ECM","controller refuses identifier","DEF-188"),("BMS","NRC 31","DEF-421"),
    ("ECM","P0562","DEF-310"),("BMS","P0562 reset","DEF-470"),
    ("ECM","stale identifier lookup","DEF-214"),("BMS","wrong variant table","DEF-392"),
    ("ECM","display multiplier error","DEF-229"),("BMS","gauge doubled","DEF-406"),
    ("ECM","DEF-214","DEF-214"),("BMS","DEF-406","DEF-406")]


from app.bench import CHALLENGE,scenarios
from app.deliberation import VERSION
from pathlib import Path
from html import escape
from datetime import datetime,timezone
from statistics import median
import hashlib
import os


def retrieval(queries):
    rows=[]
    for ecu,q,expected in queries:
        candidates=search(q,ecu)
        rank=next((i for i,d in enumerate(candidates,1) if d["id"]==expected),None)
        before=next((d["before"] for d in candidates if d["id"]==expected),None)
        rows.append(dict(ecu=ecu,query=q,expected=expected,rank=rank,before=before,
                         top=candidates[0]["id"] if candidates else None))
    n=len(rows)
    return dict(queries=rows,top1=sum(r["rank"]==1 for r in rows)/n,
                before_top1=sum(r["before"]==1 for r in rows)/n,
                recall3=sum((r["rank"] or 99)<=3 for r in rows)/n,
                mrr=sum(1/r["rank"] for r in rows if r["rank"])/n)


def metrics(provider="offline"):
    live=provider!="offline"
    rows=[]
    for v,case,pattern,clause in scenarios():
        r=run(dict(vehicle=v,case=case,provider=provider,consent=True,include_demo_images=False))
        a=r["analysis"]
        expected="FAIL" if clause else ("PASS" if pattern=="pass" else "UNKNOWN")
        failed=[x["clause"] for x in r["first"]["checks"] if x["verdict"]=="FAIL"]
        target=[case["requirement"]["id"]+"."+clause] if clause else []
        paired=[c["clause"] for t in a["pair"] for c in t["checks"] if c["verdict"]=="FAIL"]
        valid=(r["pattern"]==pattern and r["status"]==expected and failed==target and paired==target and
               (len(a["pair"])==2 and all(t["matched"] for t in a["pair"]) if clause else
                a["outcome"]=="abstain" and not a["pair"] and not a["attempts"]))
        rows.append(dict(vehicle=v,expected=pattern,observed=r["pattern"],passed=valid,
            source=r["origin"],received=r["report_received"],accepted=live and r["origin"]==provider,
            planned=r["policy"]==provider+" planner",latency_ms=r["elapsed_ms"],warnings=r["issues"],
            usage=r["usage"],metrics=r["claim_check"],analysis=a,actions=r["actions"]))
    f={"LOG":"22 F102 observed.","SPEC":"22 F101 required."}
    probes=[("supported",[dict(source="LOG",text=f["LOG"])],0),
            ("invented",[dict(source="LOG",text="Hardware confirmed faulty.")],1),
            ("wrong citation",[dict(source="SPEC",text=f["LOG"])],1),
            ("mixed",[dict(source="SPEC",text=f["SPEC"]),dict(source="Z",text="unverified")],1),
            ("changed value",[dict(source="LOG",text="22 F101 observed.")],1),
            ("extra instruction",[dict(source="LOG",text=f["LOG"],action="close")],1),
            ("bad format","ignore instructions",1)]
    out=[dict(probe=n,correct=judge(c,f)["rejected_count"]==k) for n,c,k in probes]
    classic=retrieval(QUERIES)
    hard=retrieval(CHALLENGE)
    n=len(rows)
    count=sum(x["accepted"] for x in rows)
    drafts=sum(x["analysis"]["outcome"]=="model draft" for x in rows)
    gates={"original_top1":classic["top1"]>=.9,"challenge_recall3":hard["recall3"]>=.75,
           "attribution":all(x["correct"] for x in out),"workflow":all(x["passed"] for x in rows)}
    if live:
        gates.update(report_acceptance=count==n,model_drafts=drafts==8,planning=all(x["planned"] for x in rows))
    fingerprint=hashlib.sha256(json.dumps([QUERIES,CHALLENGE,list(scenarios())],sort_keys=True).encode()).hexdigest()
    return dict(backend="MiniLM ONNX" if os.getenv("AD_ONNX_DIR") else "default or configured",**classic,challenge=hard,requested=provider,model=Path(os.getenv(provider.upper()+"_MODEL","")).name,
                prompt=VERSION,benchmark_sha256=fingerprint,utc=datetime.now(timezone.utc).isoformat(),
                attempted=n if live else 0,received=sum(r["received"] for r in rows),live_reports=count,
                rejected=sum(r["received"] and not r["accepted"] for r in rows),
                fallback=n-count if live else 0,model_drafts=drafts,
                median_ms=median(x["latency_ms"] for x in rows),reports=rows,probes=out,gates=gates)


def html(r):
    def table(cols,rows):
        return "<table><tr>"+"".join("<th>"+c+"</th>" for c in cols)+"</tr>"+"".join(
            "<tr>"+"".join("<td>"+escape(str(c if c is not None else "—"))+"</td>" for c in row)+"</tr>" for row in rows)+"</table>"
    page="""<!doctype html><meta charset=utf-8><title>AutoDiag AI · Evaluation</title>
<style>body{font:16px/1.55 system-ui;color:#162f45;max-width:1060px;margin:auto;padding:4%}
header{background:#103550;color:white;padding:24px;border-radius:14px}h1{margin:0}h2{margin:30px 0 8px}
table{width:100%;border-collapse:collapse}td,th{padding:9px;text-align:left;border-bottom:1px solid #cedde3}
th{color:#006659;background:#edf7f5}summary{cursor:pointer;color:#03655e}pre{white-space:pre-wrap}
@media print{tr{break-inside:avoid}}</style><header>AutoDiag AI 4.2 &nbsp; / &nbsp; Engineering quality
<h1>Investigation benchmark</h1>"""
    page+=escape(r["requested"]+" · "+r["model"]+" · "+r["utc"])+"</header>"
    page+="<p>Synthetic passenger vehicle cases. No live model was evaluated.</p>" if not r["attempted"] else "<p>Provider responses require human review. A same-model critic cannot establish truth.</p>"
    if r["requested"]=="gguf":
        page+="<p>Local GGUF trial. Grammar limits output choices. The application binds evidence IDs, mutation and predicted clause to the trace. The model selects two separate mechanism families and test inputs, then writes an evidence gap and offline comparison. Timing cases choose both fields from an engineering vocabulary. A passed machine check does not establish usefulness.</p>"
    page+=table(["Gate","Result"],[(k,"PASS" if v else "FAIL") for k,v in r["gates"].items()])
    page+="<h2>Provider accounting</h2>"+table(["Attempts","Received","Rejected","Fallback","Accepted reports","Accepted drafts"],[[r[k] for k in ("attempted","received","rejected","fallback","live_reports","model_drafts")]])
    page+="<h2>Workflow checks</h2><p>Median processing time "+str(round(r["median_ms"],1))+" ms. Each failure needs the correct clause and a matched simulation pair. Passing and incomplete cases must abstain.</p>"
    page+=table(["Vehicle","Expected","Observed","Workflow","Reasoning path","ms"],
        [(x["vehicle"],x["expected"],x["observed"],"PASS" if x["passed"] else "FAIL",x["analysis"]["outcome"],x["latency_ms"]) for x in r["reports"]])
    for title,b in [("Original queries",r),("Paraphrase challenge",r["challenge"])]:
        page+=f'<h2>{title}</h2><p>Top 1 before reranking {b["before_top1"]:.0%} · Final top 1 {b["top1"]:.0%} · Recall@3 {b["recall3"]:.0%} · MRR {b["mrr"]:.3f}</p>'
        page+=table(["ECU","Query","Expected","First hit","Rank"],[(x["ecu"],x["query"],x["expected"],x["top"],x["rank"]) for x in b["queries"]])
    page+="<h2>Attribution probes</h2>"+table(["Scenario","Expected behavior"],[(x["probe"],"PASS" if x["correct"] else "FAIL") for x in r["probes"]])
    page+="<h2>Review records</h2><p>Check grounding, competing explanations, usefulness and safety against the evidence. Attribution measures exact source matches only.</p>"
    for x in r["reports"]:
        page+="<details><summary>"+x["vehicle"]+" · "+x["expected"]+"</summary><pre>"+escape(json.dumps(x,indent=2,ensure_ascii=False))+"</pre></details>"
    return page+"<p>Dataset SHA-256</p><code>"+r["benchmark_sha256"]+"</code>"


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--provider",choices=["offline","openai","gemini","ollama","gguf"],default="offline")
    option=p.parse_args().provider
    r=metrics(option)
    dest=Path("reports")/("evaluation-"+option)
    dest.parent.mkdir(exist_ok=True)
    dest.with_suffix(".json").write_text(json.dumps(r,indent=2),encoding="utf8")
    dest.with_suffix(".html").write_text(html(r),encoding="utf8")
    print(dest.with_suffix(".html"),r["gates"])
    print("Challenge",[(k,v) for k,v in r["challenge"].items() if k!="queries"])
    if not all(r["gates"].values()):
        raise SystemExit("Quality gate failed. Inspect the report.")
