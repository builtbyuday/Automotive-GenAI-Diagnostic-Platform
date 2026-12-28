"""Separate model comparison. Uses the same query labels across all configurations."""
import os
import json
import hashlib
from pathlib import Path
from html import escape
from evaluate_ai import retrieval,QUERIES,CHALLENGE
from app.retrieval import encode

def compare():
    path=Path("data/intelligence/transfer.json")
    queries=json.loads(path.read_text(encoding="utf8"))
    folder=os.environ.pop("AD_ONNX_DIR")
    results={}
    try:
        for name in ("Compact","Pretrained"):
            if name=="Pretrained":
                os.environ["AD_ONNX_DIR"]=folder
            encode.cache_clear()
            results[name]={k:retrieval(q) for k,q in
                [("Reference",QUERIES),("Challenge",CHALLENGE),("Additional",queries)]}
    finally:
        os.environ["AD_ONNX_DIR"]=folder
        encode.cache_clear()
    return dict(dataset=hashlib.sha256(path.read_bytes()).hexdigest(),results=results)

if __name__=="__main__":
    data=compare()
    html="""<!doctype html><meta charset=utf-8><title>Search comparison</title>
<style>body{font:16px/1.55 system-ui;color:#16354b;margin:auto;max-width:960px;padding:4%}
th,td{padding:10px;border-bottom:1px solid #d6e5e5;text-align:left}th{background:#e1f6f3}table{width:100%}</style>
<h1>AutoDiag AI 4.2 · Historical defect search</h1>
<p>Ten synthetic historical records. The three sets contain 12, 20 and 30 labeled queries respectively.
The additional set was written for this release. No query uses a known failure pattern as a ranking boost.
The models change together. The comparison cannot isolate the effect of the encoder alone.</p>
<table><tr><th>Model</th><th>Set</th><th>Before reranking</th><th>Top 1</th><th>Recall@3</th><th>MRR</th></tr>"""
    misses=""
    for name,sets in data["results"].items():
        for title,row in sets.items():
            print(name,title,row["top1"],row["recall3"])
            html+=f'<tr><td>{name}</td><td>{title}</td><td>{row["before_top1"]:.1%}</td><td>{row["top1"]:.1%}</td><td>{row["recall3"]:.1%}</td><td>{row["mrr"]:.3f}</td></tr>'
            for q in row["queries"]:
                if q["rank"]!=1:
                    misses+=f'<tr><td>{name}</td><td>{title}</td><td>{escape(q["query"])}</td><td>{q["expected"]}</td><td>{q["top"] or "No hit"}</td></tr>'
    html+="</table><h2>Missed first hits</h2><table><tr><th>Model</th><th>Set</th><th>Query</th><th>Expected</th><th>First</th></tr>"+misses+"</table>"
    Path("reports/search.html").write_text(html,encoding="utf8")
    Path("reports/search.json").write_text(json.dumps(data,indent=2))
