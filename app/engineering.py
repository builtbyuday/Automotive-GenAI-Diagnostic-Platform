"""Read-only engineering catalog and typed graph over synthetic records."""
from collections import deque
from app.service import sample, make_tests
from app.retrieval import CASES, search
from app.trace import session

def graph(vehicle,case=None):
    a=case or sample(vehicle)
    s=a["requirement"]
    ecu=s["ecu"]
    req=s["id"]+"@"+s["revision"]
    edition=ecu+" "+s["software"]
    triples=[(s["variant"],"contains",edition),(edition,"governed by",req),
             (req,"expects",ecu+" DID "+s["did"]),(edition,"logged in",a["session"]["session_id"])]
    import json
    log=a["session"]
    # Only parse paired ReadDTCInformation exchanges. Incomplete DID reads are valid evidence.
    messages=[m for m in log["messages"] if m["ecu"]==ecu and
              bytes.fromhex(m["payload_hex"])[:1] in (b"\x19",b"\x59") or
              (m["ecu"]==ecu and bytes.fromhex(m["payload_hex"])[:2]==b"\x7f\x19")]
    faults=[]
    if messages:
        try:
            faults=session(json.dumps(dict(log,messages=messages)),log["vehicle_id"],ecu)["faults"]
        except (ValueError,TypeError,KeyError):
            faults=[]
    for f in faults:
        triples.append((a["session"]["session_id"],"records",f["code"]))
    for t in make_tests(s):
        triples.append((req,"verified by",t["id"]))
    for item in CASES:
        if item["ecu"]==ecu:
            triples.extend([(item["id"],"concerns ECU",edition.split()[0]),(item["id"],"classified as",item["signature"])])
    triples.append((edition,"revision of",ecu))
    import os
    if case is None and os.getenv("NEO4J_URI"):
        from app.optional import graph_edges
        return graph_edges(vehicle,triples)
    return triples


def impact(vehicle,start,depth=4,case=None):
    if type(depth)!=int or not 1<=depth<=6:
        raise ValueError("Depth 1–6")
    links=graph(vehicle,case)
    if start not in {x for a,_,b in links for x in (a,b)}:
        raise ValueError("Unknown node for this vehicle")
    seen={start}
    todo=deque([(start,[])])
    paths={}
    while todo:
        here,path=todo.popleft()
        if len(path)>=depth:
            continue
        for a,r,b in links:
            if here not in (a,b):
                continue
            nxt=b if here==a else a
            if nxt not in seen:
                seen.add(nxt)
                paths[nxt]=path+[[a,r,b]]
                todo.append((nxt,paths[nxt]))
    return dict(start=start,paths=paths,edges=links)


def tool(name,args):
    v=args["vehicle"]
    spec=sample(v)["requirement"]
    if name=="baseline":
        return spec
    if name=="history":
        q=args["query"]
        if not isinstance(q,str) or not 1<=len(q)<=2200:
            raise ValueError("Invalid query")
        return search(q,spec["ecu"],args.get("pattern",""))
    if name=="impact":
        return impact(v,args["node"],args.get("depth",4))
    if name=="test_plan":
        return make_tests(spec)
    raise ValueError("Unknown tool")
