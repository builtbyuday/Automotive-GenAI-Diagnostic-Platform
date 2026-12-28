"""Small loopback-only workload. Uses temporary data and synthetic inputs."""
import concurrent.futures
import json
import os
import tempfile
import threading
import time
import statistics
import urllib.request
from pathlib import Path
from http.server import ThreadingHTTPServer
from argparse import ArgumentParser


def measure(n,workers):
    if not (1<=workers<=8 and workers<=n<=200):
        raise ValueError("Use 1–8 workers and up to 200 requests")
    if any(os.getenv(k) for k in ("AUTODIAG_POSTGRES","AUTODIAG_USERS","OIDC_ISSUER","NEO4J_URI")):
        raise ValueError("Run the isolated check outside team or external database mode")
    import server
    class Local(server.Handler):
        def log_message(self,*args):
            pass
        def route(self,data):
            status,kind,body=server.dispatch(self.path,self.headers,data)
            self.send_response(status)
            self.send_header("Content-Type",kind)
            self.end_headers()
            self.wfile.write(body)
    original=server.DB
    with tempfile.TemporaryDirectory() as root, ThreadingHTTPServer(("127.0.0.1",0),Local) as http:
        server.DB=Path(root)/"test.sqlite"
        threading.Thread(target=http.serve_forever,daemon=True).start()
        def send(i):
            v="ICE" if i%2 else "EV"
            start=time.perf_counter()
            req=urllib.request.Request(f"http://127.0.0.1:{http.server_port}/work/run",
                json.dumps(dict(vehicle=v)).encode(),{"Authorization":"Bearer "+server.TOKEN})
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=120) as stream:
                item=json.load(stream)
            r=item["data"]
            if r["vehicle"]!=v or r["pattern"]!=("mapping" if v=="ICE" else "display") or not r["team"]["eligible"]:
                raise ValueError("Unexpected investigation")
            return time.perf_counter()-start,item["id"]
        try:
            with concurrent.futures.ThreadPoolExecutor(workers) as pool:
                start=time.perf_counter()
                results=list(pool.map(send,range(n)))
                took=time.perf_counter()-start
            durations=sorted(t for t,_ in results)
            if len({key for _,key in results})!=n:
                raise ValueError("Duplicate case")
            return dict(requests=n,workers=workers,seconds=round(took,3),
                        median_seconds=round(statistics.median(durations),3),
                        p95_seconds=round(durations[(95*n+99)//100-1],3),cases_per_second=round(n/took,3))
        finally:
            http.shutdown()
            server.DB=original

if __name__=="__main__":
    p=ArgumentParser()
    p.add_argument("--count",default=20,type=int)
    p.add_argument("--workers",default=4,type=int)
    o=p.parse_args()
    results=measure(o.count,o.workers)
    print(results)
    Path("reports/load.json").write_text(json.dumps(results,indent=2))
