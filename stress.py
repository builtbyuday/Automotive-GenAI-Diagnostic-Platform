"""Exhaustive byte × boundary sweep for the two synthetic signal specifications."""
from app.service import sample,investigate
from app.isolation import isolate
from pathlib import Path
import json


def sweep():
    totals={}
    for v in ("ICE","EV"):
        case=sample(v)
        case["tool"]=case["tool"][:1]
        case["session"]["messages"]=case["session"]["messages"][:5]
        reply=case["session"]["messages"][4]
        counts=dict(total=0,dual=0,failures=0)
        totals[v]=counts
        for raw in range(256):
            reply["payload_hex"]=f"62 F1 01 {raw:02X}"
            correct=raw if v=="ICE" else raw/2
            for delay in (99,100,101):
                reply["timestamp"]=1.3+delay/1000
                for delta in (0,1):
                    case["tool"][0]["display"]=correct+delta
                    result=investigate(case)
                    observations=isolate(result["transactions"],case["requirement"])
                    expected=(["timing"] if delay>100 else [])+(["display"] if delta else [])
                    valid=result["status"]==("FAIL" if expected else "PASS")
                    valid &= (len(observations)==1 and observations[0]["minimal"]==[expected]) if expected else not observations
                    if len(expected)==2:
                        valid &= [t["result"] for t in observations[0]["trials"]]==["FAIL","FAIL","PASS"]
                        counts["dual"]+=1
                    counts["total"]+=1
                    if not valid:
                        counts["failures"]+=1
    return totals


if __name__=="__main__":
    results=sweep()
    Path("reports/stress.json").write_text(json.dumps(results,indent=2))
    print(results)
    if any(t["failures"] for t in results.values()):
        raise SystemExit(1)
