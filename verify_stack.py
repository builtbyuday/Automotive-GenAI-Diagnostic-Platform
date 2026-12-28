"""Optional integration probe using a temporary sandbox."""
import os
import tempfile
import json
from pathlib import Path
from unittest.mock import patch

def verify():
    if os.getenv("AUTODIAG_POSTGRES") or os.getenv("NEO4J_URI"):
        raise SystemExit("Use an isolated environment for this probe")
    from fastapi.testclient import TestClient
    with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{
            "AUTODIAG_TOKEN":"isolated-dev","AUTODIAG_DB":str(Path(folder)/"temp.sqlite")}):
        from api import app
        c=TestClient(app)
        assert c.get("/work").status_code==401
        c.headers["authorization"]="Bearer isolated-dev"
        for v in ("ICE","EV"):
            item=c.post("/work/run",json={"vehicle":v,"include_demo_images":False}).json()
            assert item["data"]["team"]["eligible"]
            k=item["id"]
            def act(stage,**kw):
                res=c.post("/work/"+stage,json={"id":k,**kw})
                assert res.status_code==200,res.text
                return res.json()
            assert act("ask",question="Which requirement?")["chat"][0]["sources"]
            act("review",note="Evidence accepted",decision="Reviewed")
            act("ticket")
            assert c.post("/sim/issue",json={"id":k}).json()["fields"]["status"]["name"]=="Open"
            assert act("retest",fixture=True)["ticket"]["state"]=="Retest passed"
            assert act("close",note="Replay confirmed")["ticket"]["state"]=="Closed"
        assert "autodiag_total 2\n" in c.get("/metrics").text
        print("Verified full API lifecycle for both demo cases")
if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    verify()
