"""Start a local role demonstration with temporary per-role credentials."""
import os
import json
import secrets
from http.server import ThreadingHTTPServer
from server import Handler

if __name__=="__main__":
    users=[dict(user=name,project=project,role=role,token=secrets.token_urlsafe(32))
           for name,project,role in [("Analyst","Delta","engineer"),("Reviewer","Delta","reviewer"),
                                      ("Observer","Delta","viewer"),("Second project","Orbit","engineer")]]
    os.environ["AUTODIAG_USERS"]=json.dumps(users)
    with ThreadingHTTPServer(("127.0.0.1",8765),Handler) as server:
        print("Private local demonstration only. Open each role in a different tab. Do not share these links.")
        for a in users:
            print(a["user"],"http://127.0.0.1:8765/#"+a["token"],flush=True)
        server.serve_forever()
