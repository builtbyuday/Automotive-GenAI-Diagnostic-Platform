"""Run integration checks against installed extras without cloud credentials."""
import os
import base64
import tempfile
from pathlib import Path
from unittest.mock import patch

def verify():
    from fastapi.testclient import TestClient
    with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{"AUTODIAG_TOKEN":"local-test","AUTODIAG_DB":str(Path(tmp)/"x.sqlite")}):
        from api import app
        client = TestClient(app)
        assert client.get("/history").status_code==401
        client.headers["Authorization"]="Bearer local-test"
        for v in ("ICE","EV"):
            pdf = base64.b64encode(Path("data/manuals/"+v+".pdf").read_bytes()).decode()
            reply = client.post("/analyze",json=dict(vehicle=v,demo=True,pdf=pdf))
            assert reply.status_code==200,reply.text
            result = reply.json()
            assert result["observed"] and any(r["source"]=="User PDF" for r in result["sources"])
        assert len(client.get("/history").json())==2
        print("FastAPI, history and PDF checks passed")
        if os.getenv("VECTOR_DB")=="chroma" and os.getenv("WORKFLOW")=="langgraph":
            print("ChromaDB and LangGraph enabled for both cases")

if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    verify()
