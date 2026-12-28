"""Versioned MCP stdio interface for local, read-only training records."""
import json
import sys
from app.engineering import tool

VERSION="2025-06-18"
VEHICLE={"type":"string","enum":["ICE","EV"]}
STRING={"type":"string"}
def schema(name,desc,extra,required):
    return dict(name=name,description=desc,inputSchema=dict(type="object",properties={"vehicle":VEHICLE,**extra},
                required=["vehicle"]+required,additionalProperties=False),annotations={"readOnlyHint":True})

TOOLS=[
    schema("baseline","Read the vehicle requirement and software revision.",{},[]),
    schema("history","Rank same-ECU resolved incidents.",{"query":STRING,"pattern":STRING},["query"]),
    schema("impact","Trace a requirement, ECU, fault or test in the catalog.",{"node":STRING,"depth":{"type":"integer"}},["node"]),
    schema("test_plan","Return offline test vectors for the approved requirement.",{},[])]

def respond(req,ready):
    method=req.get("method")
    msg={"jsonrpc":"2.0","id":req.get("id")}
    if method=="initialize":
        msg["result"]=dict(protocolVersion=VERSION,capabilities={"tools":{}},
                           serverInfo={"name":"autodiag-evidence","version":"4.0.0"})
    elif method=="ping":
        msg["result"]={}
    elif not ready:
        msg["error"]=dict(code=-32002,message="Initialize first")
    elif method=="tools/list":
        msg["result"]={"tools":TOOLS}
    elif method=="tools/call":
        try:
            name=req["params"]["name"]
            args=req["params"]["arguments"]
            spec=next(t["inputSchema"] for t in TOOLS if t["name"]==name)
            if not set(spec["required"])<=set(args)<=set(spec["properties"]):
                raise ValueError()
            result=tool(name,args)
            msg["result"]=dict(content=[dict(type="text",text=json.dumps(result))],isError=False)
        except Exception:
            msg["result"]=dict(content=[dict(type="text",text="Invalid engineering tool or input")],isError=True)
    else:
        msg["error"]=dict(code=-32601,message="Unknown method")
    return msg

if __name__=="__main__":
    initialized=ready=False
    for line in sys.stdin.buffer:
        try:
            req=json.loads(line)
            if req.get("method")=="notifications/initialized":
                ready=initialized
            if "id" not in req:
                continue
            msg=respond(req,ready)
            if req["method"]=="initialize":
                initialized=True
        except Exception:
            msg={"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":"Invalid request"}}
        print(json.dumps(msg),flush=True)
