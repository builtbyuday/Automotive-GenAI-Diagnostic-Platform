"""Run minimal intervention searches over a copy of captured timing and display fields."""
from itertools import combinations
from app.service import evaluate,verdict


def isolate(transactions,spec):
    output=[]
    for row in transactions:
        if row["verdict"]=="PASS":
            continue
        x=row["exchange"]
        checks=row["checks"]
        failed=[c["clause"] for c in checks if c["verdict"]=="FAIL"]
        record=dict(row=x["row"],failed=failed,trials=[],minimal=[],decision="")
        output.append(record)
        if checks[0]["verdict"]!="PASS" or checks[1]["verdict"]!="PASS":
            peers=[t["exchange"]["row"] for t in transactions if t["verdict"]=="PASS"
                   and t["exchange"]["did"]==spec["did"]]
            record["peers"]=peers
            record["decision"]=("Same-session passing read at row "+str(peers[0])+
                " weakens a blanket unsupported-DID explanation." if peers else
                "No passing control. Obtain a matched valid read before inferring controller support.")
            continue
        if checks[3]["actual"]=="Missing":
            record["decision"]="Obtain the linked display observation before simulating a correction."
            continue
        value=row["observed_display"]
        options=[name for name,c in zip(("timing","display"),checks[2:]) if c["verdict"]=="FAIL"]
        for size in range(1,len(options)+1):
            for subset in combinations(options,size):
                changed=dict(x)
                shown=value
                if "timing" in subset:
                    changed["ms"]=spec["limit_ms"]
                if "display" in subset:
                    shown=round(x["raw"]*spec["scale"]+spec["offset"],6)
                checks2=evaluate(spec,changed,shown)
                state=verdict(checks2)
                record["trials"].append(dict(change=list(subset),ms=changed["ms"],display=shown,
                        result=state,remaining=[c["clause"] for c in checks2 if c["verdict"]!="PASS"]))
                if state=="PASS":
                    record["minimal"].append(list(subset))
            if record["minimal"]:
                break
        record["decision"]=("Smallest tested change yielding a pass: "+" + ".join(record["minimal"][0])
                            if record["minimal"] else "No tested change suffices. Request more evidence.")
    return output
