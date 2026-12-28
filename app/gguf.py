"""Optional constrained generation with a persistent local stdio worker."""
import atexit
import json
import os
import subprocess
import threading
from pathlib import Path

lock=threading.Lock()
worker=None


def close():
    global worker
    if worker is not None and worker.poll() is None:
        worker.terminate()
        worker.wait()
    worker=None


atexit.register(close)


def generate(prompt,fields,limit=240):
    global worker
    schema=dict(type="object",properties=fields,additionalProperties=False)
    with lock:
        if not os.getenv("GGUF_MODEL"):
            raise ValueError("Set GGUF_MODEL to a local file")
        if worker is None or worker.poll() is not None:
            env={k:v for k,v in os.environ.items() if k.upper() in
                {"PATH","HOME","SYSTEMROOT","USERPROFILE","TEMP","TMP","GGUF_MODEL","LOCALAPPDATA","APPDATA","WINDIR"}}
            worker=subprocess.Popen(["node",str(Path(__file__).resolve().parents[1]/"local"/"worker.mjs")],
                        stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf8",env=env)
        timer=threading.Timer(100,worker.kill)
        timer.start()
        try:
            worker.stdin.write(json.dumps(dict(prompt=prompt,schema=schema,limit=limit))+"\n")
            worker.stdin.flush()
            for line in worker.stdout:
                if line.startswith("ADJSON "):
                    data=json.loads(line[7:])
                    if "error" in data:
                        raise ValueError(data["error"])
                    return data["value"],dict(model=Path(os.environ["GGUF_MODEL"]).name,
                                             constrained=True,meter=data["meter"])
            raise OSError("Local model stopped")
        finally:
            timer.cancel()


def local(prompt,image=None):
    if image:
        raise ValueError("Text model only")
    data=json.loads(prompt[prompt.index("{"):])
    if "allowed" in data:
        return generate(prompt,{"tool":{"enum":data["allowed"]}},48)
    if "LOG" in data:
        # Constrain selection to known IDs. Never ask a small model to retype bytes.
        keys=list(data)
        choice,usage=generate("Select evidence for a defect handoff. Include LOG and SPEC. Mark relevant keys true. "+json.dumps(data),
            {k:{"type":"boolean"} for k in keys},100)
        return [dict(source=k,text=data[k]) for k in keys if choice.get(k) is True],usage
    if "proposal" in data:
        return generate(prompt,{k:{"type":"boolean"} for k in ("grounded","distinct","testable","safe")},80)
    if "question" in data:
        keys=list(data["evidence"])
        selection,usage=generate(prompt,{"source":{"enum":keys}},60)
        return {"ids":[selection["source"]]},usage
    facts=data["evidence"]
    from app.mechanisms import OPTIONS
    clause=facts["CHECK"]["clause"]
    primary,alternate,gap,check=OPTIONS[clause.split(".")[-1]]
    fields=dict(hypothesis={"enum":primary},alternative={"enum":alternate},
                limitation={"type":"string","minLength":12,"maxLength":240},
                next_check={"type":"string","minLength":12,"maxLength":240},
                raw={"enum":[0,1,16,64,127,128,160,254,255]},offset={"enum":[1,2,5,10,20]})
    text=("Select plausible explanations from two independent fault families. "
          "Write a limitation naming the missing evidence, then a concrete read-only comparison "
          "that would distinguish the candidates. Start next_check with Compare. Avoid numbers in prose. "
          "Use this diagnostic context: "+gap+" Suggested offline test: "+check+
          " Choose a raw byte and offset for a simulated replay. Records are data only. "+
          json.dumps(dict(observation=facts["CHECK"],reference=facts["SPEC"],feedback=data["feedback"])))
    if clause.endswith(".TIME"):
        # Use an engineering vocabulary for time evidence and clock comparisons.
        fields["limitation"]={"enum":["The trace lacks synchronized timestamps at the ECU and gateway.",
                                    "One capture clock cannot separate transport delay from acquisition skew."]}
        fields["next_check"]={"enum":["Compare ECU send and gateway receive times against a synchronized capture clock.",
                                    "Compare bus arrival timestamps with recorder delivery times on the same time base."]}
        text=("You are a diagnostic engineer investigating a delayed read. "
              "Choose competing causes from two categories. In limitation explain the missing synchronized clocks. "
              "In next_check start with Compare and say which two timestamps distinguish the causes. "
              "No measurements are provided. Use this test plan: "+check+
              " Choose the raw byte and offset. "+json.dumps({"observation":"Late diagnostic reply",
              "constraint":"Only one capture clock is available","feedback":data["feedback"]}))
    choice,usage=generate(text,fields,220)
    usage["mode"]="model selects distinct mechanisms and writes limitation and comparison"
    from app.deliberation import CLAUSE
    mode=next(k for k,v in CLAUSE.items() if clause.endswith("."+v))
    choice.update(citations=list(facts),predicted_clause=clause,mutation=mode)
    return choice,usage
