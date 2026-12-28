"""Single-engineer loopback service. Run with python server.py."""
import os
import json
import secrets
import sqlite3
import sys
import webbrowser
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from app.copilot import analyze
from app.queue import actor,transact
from app.service import presented,desk

ROOT = Path(__file__).resolve().parent
DB = Path(os.getenv("AUTODIAG_DB",str(ROOT/"cases.sqlite")))
TOKEN = os.getenv("AUTODIAG_TOKEN") or secrets.token_urlsafe(32)
LIMIT = 3000000


def audit(action, result=None):
    with sqlite3.connect(DB) as db:
        db.execute("CREATE TABLE IF NOT EXISTS audit (ts TEXT, event TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS cases (ts TEXT, body TEXT)")
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        db.execute("INSERT INTO audit VALUES (?,?)",(now,action))
        if result:
            result["created"] = now
            db.execute("INSERT INTO cases VALUES (?,?)",(now,json.dumps(result,allow_nan=False)))
            db.execute("DELETE FROM cases WHERE rowid NOT IN (SELECT rowid FROM cases ORDER BY rowid DESC LIMIT 20)")
        if action=="history":
            return [json.loads(r[0]) for r in db.execute("SELECT body FROM cases ORDER BY rowid DESC")]


def dispatch(path, headers, data):
    if path=="/":
        return 200,"text/html",(ROOT/"console.html").read_bytes()
    if path=="/service" and not (os.getenv("AUTODIAG_USERS") or os.getenv("OIDC_ISSUER")):
        return 200,"text/html",desk().encode()
    if path=="/diagnostics" and not (os.getenv("AUTODIAG_USERS") or os.getenv("OIDC_ISSUER")):
        return 200,"text/html",(ROOT/"index.html").read_bytes()
    def response(code,value):
        return code,"application/json",json.dumps(value).encode()
    if path in ("/work","/work/run","/work/get","/work/review","/work/ask","/work/ticket","/work/retest","/work/close","/work/stats","/work/compare","/sim/issue","/sim/requirements","/sim/exchange"):
        who=actor(headers.get("authorization",""),TOKEN)
        if not who:
            return response(401,{"error":"Open your private link from the terminal."})
        if len(data)>LIMIT:
            return response(413,{"error":"Maximum request 3 MB"})
        try:
            return response(200,transact(DB,who,path,json.loads(data or b"{}")))
        except PermissionError:
            return response(403,{"error":"Insufficient role"})
        except Exception as exc:
            msg=str(exc) if type(exc) is ValueError and len(str(exc))<140 else "Check the case format, session links and PNG files."
            return response(422,{"error":msg})
    if (os.getenv("AUTODIAG_USERS") or os.getenv("OIDC_ISSUER")):
        return response(403,{"error":"Legacy pages disabled in team mode"})
    if not secrets.compare_digest(headers.get("authorization","").encode(),("Bearer "+TOKEN).encode()):
        audit("denied")
        return response(401,{"error":"Open the private dashboard link from the terminal."})
    if path=="/history":
        return response(200,audit("history"))
    if path not in ("/analyze","/triage"):
        return response(404,{"error":"Unknown route"})
    if len(data)>LIMIT:
        return response(413,{"error":"Input exceeds 3 MB"})
    try:
        obj = json.loads(data)
        if path=="/triage":
            result=presented(obj)
            audit("triage "+result["status"])
            return response(200,result)
        result = analyze(obj)
        audit("analyzed "+result["vehicle"]+" "+result["provider"]+(" approved" if obj.get("approve") is True else ""),result)
        return response(200,result)
    except ImportError:
        audit("dependency missing")
        return response(422,{"error":"Optional module missing. See README for PDF and full mode."})
    except Exception as e:
        audit("invalid input")
        msg = str(e) if type(e) is ValueError and len(str(e))<120 else "Check the input format and selected vehicle."
        return response(422,{"error":msg})


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.route(b"")
    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length","-1"))
        except ValueError:
            n = -1
        if not 0<=n<=LIMIT:
            self.send_error(413)
            return
        self.route(self.rfile.read(n))
    def route(self,data):
        if self.headers.get("Host") not in ("127.0.0.1:8765","localhost:8765"):
            self.send_error(403)
            return
        status,kind,body = dispatch(self.path,self.headers,data)
        self.send_response(status)
        self.send_header("Content-Type",kind+"; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Frame-Options","DENY")
        self.end_headers()
        self.wfile.write(body)


if __name__=="__main__":
    url = "http://127.0.0.1:8765/#"+TOKEN
    if (os.getenv("AUTODIAG_USERS") or os.getenv("OIDC_ISSUER")):
        url="http://127.0.0.1:8765/  (team mode, use assigned fragment token)"
    if "--fastapi" in sys.argv:
        import uvicorn
        os.environ["AUTODIAG_TOKEN"] = TOKEN
        print("Private dashboard link",url,flush=True)
        uvicorn.run("api:app",host="127.0.0.1",port=8765)
    else:
        with ThreadingHTTPServer(("127.0.0.1",8765),Handler) as server:
            print("Private dashboard link",url,flush=True)
            if "--no-browser" not in sys.argv and not (os.getenv("AUTODIAG_USERS") or os.getenv("OIDC_ISSUER")):
                threading.Timer(.4,webbrowser.open,args=(url,)).start()
            server.serve_forever()
