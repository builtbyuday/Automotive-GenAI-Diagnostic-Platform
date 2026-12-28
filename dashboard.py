"""Package benchmark evidence as an offline decision record, including failed attempts."""
import json
from pathlib import Path
from html import escape as esc
from hashlib import sha256

root=Path("reports")
read=lambda name:json.loads((root/name).read_text(encoding="utf8"))
pilot=read("pilot/evaluation-gguf.json")
middle=read("constrained/evaluation-gguf.json")
audit=read("claim-audit.json")
guard=read("guard/evaluation-gguf.json")
live=read("evaluation-gguf.json")
if pilot["benchmark_sha256"]!=live["benchmark_sha256"] or live["prompt"]!="paired-5":
    raise SystemExit("Check the benchmark and prompt versions before comparison.")
stress=read("stress.json")
search=read("search.json")["results"]
page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>AutoDiag AI 4.2 | Model trial</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f6f9;color:#193249;font:16px/1.55 system-ui}
main{max-width:1120px;margin:auto;padding:3vw}header{background:#122d43;color:white;padding:28px;border-radius:18px}
small{font-weight:700;letter-spacing:.11em;text-transform:uppercase;color:#14756f}header small{color:#78e2d6}
h1{font-size:clamp(26px,4vw,44px);line-height:1.13;letter-spacing:-.04em;margin:14px 0}h2{margin:34px 0 10px;letter-spacing:-.025em}
p{max-width:85ch;margin:9px 0}article,section{background:white;padding:20px;border:1px solid #dce3ee;border-radius:14px;overflow:auto}
.grid,.pair{display:grid;gap:12px;grid-template-columns:repeat(4,1fr);margin:14px 0}.pair{grid-template-columns:1fr 1fr}
b.num{font-size:32px;display:block}table{border-collapse:collapse;width:100%;font-size:15px;text-align:left}th,td{padding:11px;border-bottom:1px solid #dee5ec}
th{color:#185953;background:#e7f5f2}select{font:inherit;padding:9px;border:1px solid #829bae;border-radius:8px;background:white}
.warn{border-left:5px solid #b96b23;padding:10px 16px;background:#fff5e4;color:#714217}
summary{cursor:pointer;color:#126e66;font-weight:bold}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}
@media(max-width:730px){.grid{grid-template-columns:1fr 1fr}.pair{grid-template-columns:1fr}article,section{padding:12px}}
@media print{[hidden]{display:block!important}article{break-inside:avoid}select{display:none}}
</style><main><header><small>AutoDiag AI 4.2 &nbsp; / &nbsp; Engineering evidence</small>
<h1>Can the model explain a diagnostic failure?</h1>
<p>Local CPU trial of Qwen2.5 0.5B Instruct, Q4_K_M. All four runs use the same 12 synthetic ICE and EV scenarios. Inspect the drafts before deciding whether they are useful.</p></header>"""
def table(head,rows):
    return "<section><table><tr>"+"".join("<th>"+esc(x)+"</th>" for x in head)+"</tr>"+"".join(
        "<tr>"+"".join("<td>"+esc(str(x))+"</td>" for x in row)+"</tr>" for row in rows)+"</table></section>"

cards=[("Selected evidence",f'{live["live_reports"]}/12'),("Drafts accepted",f'{live["model_drafts"]}/8'),
       ("Abstentions",str(sum(x["analysis"]["outcome"]=="abstain" for x in live["reports"]))+"/4"),
       ("Median run",f'{live["median_ms"]/1000:.1f} s')]
page+='<div class=grid>'+''.join(f'<article><small>{k}</small><b class=num>{v}</b></article>' for k,v in cards)+'</div>'
page+='<p class=warn>Acceptance measures automated checks. A same-model critic can accept vague or contradictory language. Independent engineering ratings and human time savings remain unmeasured.</p>'
page+='<h2>01 &nbsp; What changed between runs?</h2>'
page+=table(["Run","Planner completed","Accepted excerpts","Drafts accepted","All machine gates"],[
    [name,sum(x["planned"] for x in r["reports"]),r["live_reports"],r["model_drafts"],"Pass" if all(r["gates"].values()) else "Fail"]
    for name,r in [("Free-text pilot",pilot),("Constrained revision",middle),("Arithmetic guard",guard),("Controlled timing",live)]])
page+='<p>The pilot wrote both explanations. The revisions choose one candidate from each of two different engineering categories and write a limitation and comparison. In the final run, timing limitations and comparisons also come from fixed choices. All select replay inputs. The last two runs use a separate arithmetic guard. Python supplies the clause, mutation and evidence IDs and decides the verdict. This comparison uses development data.</p>'
page+='<h3>What the critic missed</h3><p>The constrained revision described a 101 ms response against a 100 ms limit as a 100 ms difference. Python calculates the 1 ms overrun from the trace. The final guard checks common descriptions of elapsed time and some incomplete sentences independently of the critic.</p>'
page+=table(["Second run","Retrospective findings"],[(x["case"],", ".join(x["issues"])) for x in audit["retrospective"] if x["issues"]])
stats=audit["summary"]
page+=f'<p>Controlled probes across four phrasing patterns and twenty timing combinations. {stats["valid"]} valid and {stats["invalid"]} misleading claims, {stats["false_accept"]} false accepts and {stats["false_reject"]} false rejections. This covers selected numeric expressions only.</p>'
page+='<p>The third run withheld both timing drafts. A separate prompt-only test claimed the capture clock was missing. The fourth run instead offered specific clock comparisons and evidence gaps as controlled choices. This trades free generation for verifiable timing language.</p>'
page+='<h2>02 &nbsp; Inspect case evidence</h2><label>Scenario &nbsp; <select id=choose>'
cases=""
for i,(x,y) in enumerate(zip(pilot["reports"],live["reports"])):
    label=y["vehicle"]+" · "+y["expected"]
    page+=f'<option value="{i}">{label}</option>'
    body=f'<h3>{label}</h3>'
    if y["analysis"].get("facts"):
        body+='<p>'+esc(y["analysis"]["facts"]["LOG"])+'</p>'
    body+='<div class=pair>'
    for name,r in [("Pilot",x),("Final",y)]:
        a=r["analysis"]
        body+='<article><small>'+name+' / '+esc(a["outcome"])+'</small>'
        if a["draft"]:
            for k in ["hypothesis","alternative","limitation","next_check"]:
                body+='<p><b>'+k.replace("_"," ").capitalize()+'</b><br>'+esc(a["draft"][k])+'</p>'
        else:
            body+='<p>'+esc(a["reason"])+'</p>'
        body+='<details><summary>Decision history</summary><pre>'+esc(json.dumps(a["history"],indent=2))+'</pre></details></article>'
    body+='</div>'
    interim=middle["reports"][i]["analysis"]
    if interim["draft"]:
        body+='<details><summary>Intermediate draft before the arithmetic guard</summary><pre>'+esc(json.dumps(interim["draft"],indent=2))+'</pre></details>'
    if y["analysis"].get("timing"):
        control=guard["reports"][i]["analysis"]
        body+='<details><summary>Third run · timing decisions</summary><pre>'+esc(json.dumps(control["history"],indent=2))+'</pre></details>'
        t=y["analysis"]["timing"]
        body+=f'<p><strong>Calculated overrun</strong> &nbsp; {t["actual_ms"]:g} ms − {t["limit_ms"]:g} ms = {t["overrun_ms"]:g} ms</p>'
    if y["analysis"]["pair"]:
        body+=table(["Replay","Response","ms","Display","Expected","Actual"],[(t["kind"],t["exchange"]["response"],t["exchange"]["ms"],t["display"],t["expected"],t["actual"]) for t in y["analysis"]["pair"]])
    cases+=f'<div class=case {"" if i==0 else "hidden"}>'+body+'</div>'
page+='</select></label>'+cases
page+='<h2>03 &nbsp; Historical defect retrieval</h2>'
page+=table(["Model","Query set","Queries","Before reranking","Top 1","Recall@3","MRR"],[
    [name,title,len(row["queries"]),f'{row["before_top1"]:.1%}',f'{row["top1"]:.1%}',f'{row["recall3"]:.1%}',f'{row["mrr"]:.3f}']
    for name,sets in search.items() for title,row in sets.items()])
page+='<p>BM25 and semantic candidates use ten synthetic defects. The pretrained configuration changes both the encoder and the reranker. No measured failure-pattern bonus is used.</p>'
page+='<h2>04 &nbsp; Failure isolation</h2>'
page+=table(["Vehicle","Inputs","Compound faults","Unexpected outcomes"],[(k,v["total"],v["dual"],v["failures"]) for k,v in stress.items()])
page+='<p>One-byte values from 0 through 255, delays of 99, 100 and 101 ms, and two display conditions. Only in-memory copies are modified. A simulated pass does not prove a real repair.</p>'
page+='<details><summary>Run identifiers</summary><pre>'+esc(json.dumps(dict(utc=live["utc"],benchmark=live["benchmark_sha256"],model=read("../local/manifest.json")["qwen.gguf"],pilot=pilot["prompt"],revision=live["prompt"]),indent=2))+'</pre></details>'
page+='''<script>document.querySelector('#choose').onchange=e=>document.querySelectorAll('.case').forEach((c,i)=>c.hidden=i!==Number(e.target.value))</script></main></html>'''
(root/"Model-Trial.html").write_text(page,encoding="utf8")
