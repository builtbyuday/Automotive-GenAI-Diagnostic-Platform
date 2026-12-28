"""Live targeted regression for the two delay cases only. Keeps the complete trial intact."""
import json
from pathlib import Path
from app.bench import scenarios
from app.investigator import run

if __name__=="__main__":
    results=[]
    for v,a,pattern,_ in scenarios():
        if pattern!="late":
            continue
        r=run(dict(vehicle=v,case=a,provider="gguf",consent=True,include_demo_images=False))
        print(v,r["analysis"]["draft"],r["analysis"]["history"],flush=True)
        results.append(r)
    Path("reports/timing-trial.json").write_text(json.dumps(results,indent=2))
    if not all(x["analysis"]["draft"] and x["analysis"]["timing"]["overrun_ms"]==1 and x["origin"]=="gguf" for x in results):
        raise SystemExit("Timing draft check failed")
