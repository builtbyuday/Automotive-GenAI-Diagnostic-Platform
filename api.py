import os
from fastapi import FastAPI, Request, Response
from starlette.concurrency import run_in_threadpool
from server import dispatch, LIMIT

if not os.getenv("AUTODIAG_TOKEN"):
    raise RuntimeError("Set AUTODIAG_TOKEN or run python server.py --fastapi")
app = FastAPI(title="AutoDiag AI",version="4.0")


@app.get("/")
@app.get("/service")
@app.post("/sim/issue")
@app.post("/sim/requirements")
@app.post("/sim/exchange")
@app.get("/work")
@app.get("/work/stats")
@app.post("/work/ask")
@app.post("/work/ticket")
@app.post("/work/close")
@app.post("/work/retest")
@app.post("/work/compare")
@app.post("/work/run")
@app.post("/work/get")
@app.post("/work/review")
@app.get("/diagnostics")
@app.post("/triage")
@app.get("/history")
@app.post("/analyze")
async def handle(request:Request):
    raw = bytearray()
    async for block in request.stream():
        raw.extend(block)
        if len(raw)>LIMIT:
            return Response(status_code=413)
    status,kind,body = await run_in_threadpool(dispatch,request.url.path,request.headers,bytes(raw))
    return Response(body,status,media_type=kind,headers={"Cache-Control":"no-store","X-Frame-Options":"DENY"})


@app.get("/metrics")
async def metrics(request:Request):
    code,kind,body=await run_in_threadpool(dispatch,"/work/stats",request.headers,b"")
    if code!=200:
        return Response(status_code=code)
    import json
    values=json.loads(body)
    return Response("".join(f"autodiag_{k} {v}\n" for k,v in values.items() if isinstance(v,(int,float))),media_type="text/plain")
