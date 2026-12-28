"""Short-lived local MCP session per action. No shell commands from model output."""
import json
import sys
import os
import subprocess
from app.config import PROJECT_ROOT

def call(name,**kw):
    init={"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"AutoDiag","version":"4.0"}}
    lines=[dict(id=1,method="initialize",params=init),dict(method="notifications/initialized"),
           dict(id=2,method="tools/list"),dict(id=3,method="tools/call",params=dict(name=name,arguments=kw))]
    data="".join(json.dumps(dict(item,jsonrpc="2.0"))+"\n" for item in lines)
    env={k:v for k,v in os.environ.items() if k.upper() in
        {"SYSTEMROOT","WINDIR","PATH","TEMP","TMP","HOME","USERPROFILE","APPDATA","LOCALAPPDATA",
        "AD_ONNX_DIR","AD_ENCODER_DIR","AD_RERANK_DIR","HISTORY_DB","NEO4J_URI","NEO4J_USER","NEO4J_PASSWORD","ANONYMIZED_TELEMETRY","PYTHONUTF8"}}
    out=subprocess.run([sys.executable,str(PROJECT_ROOT/"engineering_mcp.py")],text=True,input=data,
                       capture_output=True,env=env,timeout=60,check=True)
    reply=[json.loads(line) for line in out.stdout.splitlines()]
    if [r["id"] for r in reply]!=[1,2,3] or reply[0]["result"]["protocolVersion"]!=init["protocolVersion"]:
        raise ValueError("MCP initialization failed")
    if name not in {d["name"] for d in reply[1]["result"]["tools"]} or reply[2]["result"]["isError"]:
        raise ValueError("MCP tool rejected the request")
    return json.loads(reply[2]["result"]["content"][0]["text"])
