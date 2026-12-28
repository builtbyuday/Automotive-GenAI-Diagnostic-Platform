"""Opt-in model adapter. Credentials remain in the environment."""
import json
import os
import urllib.request


def local_json(prompt,image=None):
    model=os.environ.get("OLLAMA_MODEL")
    if not model:
        raise ValueError("Set OLLAMA_MODEL to an installed model")
    message={"role":"user","content":prompt}
    if image:
        message["images"]=[image]
    body={"model":model,"messages":[message],"stream":False,"format":"json","options":{"temperature":0}}
    if "array" in prompt.lower() and "json array" in prompt.lower():
        message["content"]+='\nWrap the array under the key items in a JSON object.'
    req=urllib.request.Request("http://127.0.0.1:11434/api/chat",json.dumps(body).encode(),
                              {"Content-Type":"application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=60) as stream:
        result=json.load(stream)
    value=json.loads(result["message"]["content"])
    if isinstance(value,dict) and "items" in value:
        value=value["items"]
    return value,dict(input_tokens=result.get("prompt_eval_count",0),output_tokens=result.get("eval_count",0))
