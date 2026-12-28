"""Project-scoped conversations, local issue simulator and regression traceability."""
import json
import secrets
import statistics
from app.agents import answer,draft
from app.catalog import BASE,compare,requirements
from app.service import investigate,replay
import base64


def init(c):
    c.execute("CREATE TABLE IF NOT EXISTS turns (project TEXT, id TEXT, author TEXT, body TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS tickets (project TEXT, id TEXT, ref TEXT, state TEXT, data TEXT, PRIMARY KEY(project,id))")


def history(c,project,key,user):
    return [json.loads(row["body"]) for row in c.execute("SELECT body FROM turns WHERE project=? AND id=? AND author=? ORDER BY rowid",(project,key,user))]


def stats(c,project):
    rows=c.execute("SELECT payload,state FROM work WHERE project=? ORDER BY rowid DESC LIMIT 100",(project,)).fetchall()
    docs=[json.loads(x["payload"]) for x in rows]
    times=sorted(d["elapsed_ms"] for d in docs)
    return dict(total=len(docs),failures=sum(d["status"]=="FAIL" for d in docs),
        reviewed=sum(x["state"]=="Reviewed" for x in rows),
        median_ms=round(statistics.median(times),2) if times else None,
        rejected=sum(d["claim_check"]["rejected_count"] for d in docs),
        measured_provider_reports=sum(d["origin"] in ("openai","gemini","ollama","gguf") for d in docs),
        tests=sum(len(d["tests"]) for d in docs),
        tickets=[dict(t) for t in c.execute("SELECT id,ref,state FROM tickets WHERE project=? ORDER BY rowid DESC LIMIT 100",(project,))])


def process(c,who,item,path,obj,now):
    project,user,role=who["project"],who["user"],who["role"]
    key=item["id"]
    r=json.loads(item["payload"])
    if path=="/work/ask":
        response=answer(r,obj["question"],history(c,project,key,user)[-5:],obj.get("provider","offline"),obj.get("consent",False))
        c.execute("INSERT INTO turns VALUES (?,?,?,?)",(project,key,user,json.dumps(response)))
    if path=="/work/compare":
        data=base64.b64decode(obj["file"],validate=True)
        differences=compare(r["spec"],data)
        mismatch=any(not i["ok"] for i in differences)
        return dict(comparison=differences,baseline=r["spec"]["id"],affected=[
            k for k in r["graph"]["paths"] if k.startswith(r["spec"]["id"]+"-")] if mismatch else [])
    if path=="/sim/issue":
        saved=c.execute("SELECT ref,state,data FROM tickets WHERE project=? AND id=?",(project,key)).fetchone()
        if saved is None:
            raise ValueError("No issue")
        fields=json.loads(saved["data"])["fields"]
        return dict(key=saved["ref"],fields=dict(fields,status={"name":saved["state"]}),simulated=True)
    if path=="/work/ticket":
        if role not in ("engineer","owner","reviewer"):
            raise PermissionError()
        if item["state"]!="Reviewed" or not r["team"]["eligible"]:
            raise ValueError("Requires a reviewed failure with matched verification checks")
        ref="SIM-"+secrets.token_hex(4).upper()
        record=dict(fields=draft(r,key),created=now,author=user,attempts=[])
        c.execute("INSERT INTO tickets VALUES (?,?,?,?,?) ON CONFLICT(project,id) DO NOTHING",
                  (project,key,ref,"Open",json.dumps(record)))
    query="SELECT ref,state,data FROM tickets WHERE project=? AND id=?"
    ticket=c.execute(query,(project,key)).fetchone()
    if path in ("/work/retest","/work/close"):
        if not ticket:
            raise ValueError("Create a simulated issue first")
        record=json.loads(ticket["data"])
        current=ticket["state"]
        if path=="/work/retest":
            if role not in ("owner","engineer"):
                raise PermissionError()
            if current not in ("Open","Rework"):
                raise ValueError("Issue is not awaiting retest")
            case=obj.get("case")
            if case is None and obj.get("fixture") is True:
                if not r.get("fixture"):
                    raise ValueError("Custom investigation requires an uploaded retest")
                case=json.loads((BASE/(r["vehicle"]+"-retest.json")).read_text())
            if not case or case["requirement"]!=r["spec"] or case["session"]["session_id"]==r["session"]:
                raise ValueError("Provide a different session for the same requirement")
            if not case["session"]["session_id"] or any(t["session"]==case["session"]["session_id"] for t in record["attempts"]):
                raise ValueError("Retest session IDs must be unique")
            observed=investigate(dict(case,provider="offline"))
            original_rows=[t["exchange"]["row"] for t in r["transactions"]]
            observed_rows=[t["exchange"]["row"] for t in observed["transactions"]]
            same=original_rows==observed_rows
            covered=all(replay(r["spec"],t)["matched"] for t in r["tests"])
            good=observed["status"]=="PASS" and same and covered
            new="Retest passed" if good else "Rework"
            record["attempts"].append(dict(session=observed["session_id"],finding=observed["status"],
                coverage=same,replays=covered,summary=observed["summary"],when=now,actor=user,transactions=observed["transactions"]))
        else:
            if role not in ("owner","reviewer"):
                raise PermissionError()
            note=obj.get("note","").strip()
            if current!="Retest passed" or not 5<=len(note)<=1500:
                raise ValueError("Requires passing retest and a closure note")
            new="Closed"
            record.update(closed=now,reviewer=user,note=note)
        cur=c.execute("UPDATE tickets SET state=?,data=? WHERE project=? AND id=? AND state=? AND data=?",
                      (new,json.dumps(record),project,key,current,ticket["data"]))
        if cur.rowcount!=1:
            raise ValueError("Record changed. Refresh queue.")
        ticket=c.execute(query,(project,key)).fetchone()
    return dict(chat=history(c,project,key,user)[-30:],ticket=dict(ref=ticket["ref"],state=ticket["state"],
                **json.loads(ticket["data"])) if ticket else None)
