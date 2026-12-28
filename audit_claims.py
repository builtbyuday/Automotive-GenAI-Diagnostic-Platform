"""Recheck the pre-guard trial and exercise numeric claims using controlled contrasts."""
from app.grounding import audit,timing
import json
from pathlib import Path


def probes():
    for limit in (50,100,250,500):
        for extra in (1,2,5,10,25):
            actual=limit+extra
            check=dict(clause="TEST.TIME",expected=f"≤ {limit} ms",actual=f"{actual} ms")
            for template in ["The limit was exceeded by {} ms.","There was a {} ms difference.",
                             "The overrun is {} ms.","The reply arrived {} ms late."]:
                for value,label in [(extra,True),(limit,False),(actual,False)]:
                    text=template.format(value)
                    d=dict(hypothesis="Possible transport latency.",alternative="Recorder buffering.",
                           limitation=text,next_check="Compare capture clocks.")
                    yield dict(check=check,claim=text,valid=label,accepted=not audit(d,check))


def retrospective():
    raw=json.loads(Path("reports/constrained/evaluation-gguf.json").read_text())
    out=[]
    for record in raw["reports"]:
        a=record["analysis"]
        if a["draft"]:
            check=a["facts"]["CHECK"]
            out.append(dict(case=record["vehicle"]+" "+record["expected"],timing=timing(check),
                            issues=audit(a["draft"],check)))
    return out


if __name__=="__main__":
    rows=list(probes())
    stats=dict(valid=sum(r["valid"] for r in rows),invalid=sum(not r["valid"] for r in rows),
               false_accept=sum(not r["valid"] and r["accepted"] for r in rows),
               false_reject=sum(r["valid"] and not r["accepted"] for r in rows))
    result=dict(summary=stats,retrospective=retrospective(),probes=rows)
    print(stats,result["retrospective"])
    Path("reports/claim-audit.json").write_text(json.dumps(result,indent=2))
    if stats["false_accept"] or stats["false_reject"]:
        raise SystemExit(1)
