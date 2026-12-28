"""Synthetic case matrix with labels independent of service verdict construction."""
from app.service import sample

LABELS={"mapping":"REQ","rejected":"RES","late":"TIME","display":"UI",
        "pass":None,"incomplete":None}
SYMPTOMS={
    "mapping":"The parameter disappeared after a configuration refresh.",
    "rejected":"Read refused in the current software version.",
    "late":"Capture ends before the parameter is available.",
    "display":"The engineering value is one unit higher than expected.",
    "pass":"Please check this capture.",
    "incomplete":"No screen value was recorded."}


def scenarios():
    for v in ("ICE","EV"):
        for pattern,clause in LABELS.items():
            a=sample(v)
            a["defect"]=SYMPTOMS[pattern]
            log=a["session"]
            log["messages"]=log["messages"][:5]
            req,res=log["messages"][-2:]
            a["tool"]=a["tool"][:1]
            ref=66 if v=="ICE" else 80
            a["tool"][0]["display"]=ref
            if pattern=="mapping":
                req["payload_hex"]="22 F1 02"
                res["payload_hex"]="62 F1 02 03"
            if pattern=="rejected":
                res.update(payload_hex="7F 22 31",service_id="0x7F")
                a["tool"][0]["display"]=None
            if pattern=="late":
                res["timestamp"]=1.401
            if pattern=="display":
                a["tool"][0]["display"]=ref+1
            if pattern=="incomplete":
                a["tool"][0]["display"]=None
            yield v,a,pattern,clause


CHALLENGE=[
 ("ECM","A parameter vanished following the service software refresh","DEF-214"),
 ("BMS","outdated DID list selected by scan client","DEF-392"),
 ("ECM","ECM returned 7F 22 31 for a valid data item","DEF-188"),
 ("BMS","valid read denied by battery controller","DEF-421"),
 ("ECM","request completed after the allowed window","DEF-172"),
 ("BMS","data capture slows down replies","DEF-389"),
 ("ECM","engineering units inconsistent with the payload","DEF-229"),
 ("BMS","screen percentage shows twice the charge","DEF-406"),
 ("ECM","module reboots during supply sag","DEF-310"),
 ("BMS","voltage dips when starting","DEF-470"),
 ("ECM","read interrupted by deadline under load","DEF-172"),
 ("BMS","app uses obsolete identifier for charge field","DEF-392"),
 ("ECM","displayed measurement differs from raw byte","DEF-229"),
 ("BMS","recorded charge appears doubled in UI","DEF-406"),
 ("ECM","rejected supported data identifier","DEF-188"),
 ("BMS","negative response NRC 31 on approved read","DEF-421"),
 ("ECM","P0562 following reset","DEF-310"),
 ("BMS","undervoltage during startup","DEF-470"),
 ("ECM","incorrect parameter mapping after update","DEF-214"),
 ("BMS","timeout while logging a snapshot","DEF-389")]
