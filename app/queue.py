"""Local team queue. Projects and privileges are resolved by server, never client fields."""
from contextlib import closing
import json
import os
import secrets
import sqlite3
from datetime import datetime,timezone
from app.investigator import run
from app.agents import coordinate
from app import lifecycle
from app.optional import PgStore,principal
from time import perf_counter


def actor(token,local):
    if os.getenv("OIDC_ISSUER"):
        return principal(token)
    accounts=json.loads(os.environ.get("AUTODIAG_USERS","[]"))
    if not accounts:
        accounts=[dict(token=local,user="Local engineer",project="Sandbox",role="owner")]
    for a in accounts:
        if a["token"] and secrets.compare_digest(token.encode(),("Bearer "+a["token"]).encode()):
            return {k:a[k] for k in ("user","project","role")}
    return None


def transact(db,who,path,obj):
    project=who["project"]
    user=who["user"]
    role=who["role"]
    if role not in ("viewer","engineer","reviewer","owner"):
        raise PermissionError()
    if path=="/work/run":
        if role not in ("engineer","owner"):
            raise PermissionError()
        start=perf_counter()
        result=run(obj)
        result["team"]=coordinate(result)
        result["fixture"]=not obj.get("case") and not obj.get("complaint") and not obj.get("images")
        result["elapsed_ms"]=round((perf_counter()-start)*1000,2)
    now=datetime.now(timezone.utc).isoformat(timespec="seconds")
    pg=os.getenv("AUTODIAG_POSTGRES")
    with closing(PgStore(pg) if pg else sqlite3.connect(db)) as cn, cn:
        cn.row_factory=sqlite3.Row
        cn.execute("CREATE TABLE IF NOT EXISTS work (id TEXT PRIMARY KEY, project TEXT, author TEXT, created TEXT, variant TEXT, finding TEXT, state TEXT, payload TEXT)")
        cn.execute("CREATE TABLE IF NOT EXISTS decisions (id TEXT, project TEXT, actor TEXT, ts TEXT, state TEXT, note TEXT)")
        lifecycle.init(cn)
        if path in ("/sim/requirements","/sim/exchange"):
            from app.catalog import BASE,requirements
            vehicle=obj["vehicle"]
            if vehicle not in ("ICE","EV"):
                raise ValueError("Select a supported catalog")
            item=requirements(vehicle)
            if path=="/sim/requirements":
                return {"simulated":True,"data":{"type":"workitems","id":item["item"]["key"],"attributes":item["item"]}}
            return {"simulated":True,"reqif":(BASE/(vehicle+".reqif")).read_text(),"trace":item["trace_id"]}
        if path=="/work/stats":
            return lifecycle.stats(cn,project)
        if path=="/work":
            rows=cn.execute("SELECT id,author,created,variant,finding,state FROM work WHERE project=? ORDER BY rowid DESC LIMIT 50",(project,))
            return dict(identity=who,cases=[dict(r) for r in rows],stats=lifecycle.stats(cn,project))
        key=obj.get("id")
        if path=="/work/run":
            key=secrets.token_hex(6)
            state="Needs evidence" if result["status"]=="UNKNOWN" else "Awaiting review"
            cn.execute("INSERT INTO work VALUES (?,?,?,?,?,?,?,?)",(key,project,user,now,result["vehicle"],
                       result["status"],state,json.dumps(result,allow_nan=False)))
            cn.execute("INSERT INTO decisions VALUES (?,?,?,?,?,?)",(key,project,user,now,state,"Created"))
        if path=="/work/review":
            if role not in ("owner","reviewer"):
                raise PermissionError()
            note=obj.get("note","").strip()
            state=obj.get("decision")
            if not 5<=len(note)<=1500 or state not in ("Returned","Reviewed"):
                raise ValueError("Enter a review note and valid outcome")
            cur=cn.execute("""UPDATE work SET state=? WHERE id=? AND project=?
              AND (state='Awaiting review' OR (state='Needs evidence' AND ?='Returned'))""",(state,key,project,state))
            if cur.rowcount!=1:
                raise ValueError("Case unavailable, incomplete or already reviewed")
            cn.execute("INSERT INTO decisions VALUES (?,?,?,?,?,?)",(key,project,user,now,state,note))
        row=cn.execute("SELECT * FROM work WHERE id=? AND project=?",(key,project)).fetchone()
        if row is None:
            raise ValueError("Case unavailable")
        extra=lifecycle.process(cn,who,row,path,obj,now)
        if path in ("/work/compare","/sim/issue"):
            return extra
        events=cn.execute("SELECT actor,ts,state,note FROM decisions WHERE id=? AND project=? ORDER BY rowid",(key,project))
        return dict(id=key,state=row["state"],data=json.loads(row["payload"]),events=[dict(e) for e in events],**extra)
