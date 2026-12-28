"""Reusable, self-contained SVG evidence views for the dashboard and demo exports."""
from html import escape
import textwrap
TITLES = ["Locate the failing transaction","Compare expected and actual results",
          "Find similar resolved defects","Generate regression tests","Rank competing explanations"]
INK="#112b3c"
MUTED="#456074"
TEAL="#006d64"
RED="#a93921"
GOLD="#825109"


def view(r,n):
    s=r["requirement"]
    x=r["first"]["exchange"]
    parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720" font-family="DejaVu Sans, sans-serif">']
    def rect(x,y,w,h,col="#ffffff",radius=12):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}" rx="{radius}"/>')
    def text(x,y,value,size=21,color=INK,bold=False,width=1120):
        t=str(value)
        sz=min(size,max(12,int(width/(max(len(t),1)*.64))))
        t=textwrap.shorten(t,width=max(5,int(width/(sz*.64))),placeholder="…")
        parts.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{color}" font-weight="{700 if bold else 400}">{escape(t)}</text>')
    def wrap(x,y,value,width,sz=21,lines=2):
        rows=textwrap.wrap(value,max(10,int(width/(sz*.61))))
        for i,line in enumerate(rows[:lines]):
            text(x,y+i*(sz+7),line+("…" if i==lines-1 and len(rows)>lines else ""),sz,width=width)
    rect(0,0,1280,720,"#eff4f6",0)
    rect(0,0,1280,151,INK,0)
    text(48,46,f'AUTODIAG   /   SERVICE TOOL     +     0{n}   OF   05',19,"#87e4ce",True)
    text(48,111,TITLES[n-1],38,"white",True,1010)
    text(1020,49,s["vehicle"]+"   /   "+s["ecu"],21,"white",True,215)
    text(1020,104,s["id"]+"  r"+s["revision"],20,"#87e4ce",True,210)
    rect(48,178,1184,78,"#dcece9")
    text(72,225,r["summary"],24,INK,True)
    def table(cols, rows, top, step):
        for a,b in cols:
            text(a,top,b,16,MUTED,True)
        for i,row in enumerate(rows):
            y=top+15+i*step
            rect(48,y,1184,step-6)
            for j,value in enumerate(row):
                a=cols[j][0]
                width=(cols[j+1][0] if j+1<len(cols) else 1228)-a-10
                text(a,y+step*.57,value,21,{"FAIL":RED,"PASS":TEAL,"UNKNOWN":GOLD}.get(value,INK),j==0 or value in ("FAIL","PASS"),width)
    if n==1:
        text(52,301,"DEFECT DESCRIPTION",17,TEAL,True)
        wrap(52,339,r["defect"],1150,25)
        rows=[]
        for t in r["transactions"]:
            a=t["exchange"]
            rows.append((str(a["row"])+" → "+str(a.get("end_row","?")),"22 "+a["did"],a.get("response","No final reply"),str(a.get("ms","—")),t["verdict"]))
        selected=next(i for i,t in enumerate(r["transactions"]) if t==r["first"])
        begin=max(0,selected-2)
        table([(72,"LOG ROWS"),(268,"REQUEST"),(492,"FINAL RESPONSE"),(870,"DELAY (ms)"),(1060,"RESULT")],rows[begin:begin+3],410,66)
        foot="Request rows are linked by session ID and tool operation. The first failing row takes priority."
    if n==2:
        text(52,306,f'{s["label"]}    /    Variant {s["variant"]}    /    ECU software {s["software"]}',23,TEAL,True)
        table([(72,"CLAUSE"),(350,"EXPECTED"),(690,"OBSERVED"),(1050,"RESULT")],
              [(a["clause"],a["expected"],a["actual"],a["verdict"]) for a in r["first"]["checks"]],362,64)
        foot=f'Formula: raw × {s["scale"]} + {s["offset"]} {s["unit"]}. Unknown means there is insufficient applicable evidence.'
    if n==3:
        for i,h in enumerate(r["history"]):
            y=282+180*i
            rect(48,y,1184,164)
            text(74,y+40,h["id"]+"    /    "+h["ecu"],22,TEAL,True)
            text(520,y+40,f'Cosine {h["similarity"]:.3f}    /    Pattern {"match" if h["pattern_match"] else "differs"}    /    Rank score {h["score"]:.3f}',19,MUTED,True,680)
            text(74,y+90,h["symptom"],22)
            text(74,y+132,"Prior resolution: "+h["resolution"],20,TEAL)
        if not r["history"]:
            text(72,382,"No prior case cleared the similarity threshold.",26)
        foot="Same ECU only. Semantic similarity contributes 55% and matching failure pattern contributes 45%."
    if n==4:
        table([(72,"TEST ID"),(300,"SCENARIO"),(630,"DELAY (ms)"),(840,"EXPECTED"),(1050,"REPLAY")],
              [(a["id"],a["kind"],str(a["exchange"]["ms"]),a["expected"],a["actual"]) for a in r["tests"]],295,34)
        foot=f'{sum(t["matched"] for t in r["tests"])} / {len(r["tests"])} replay verdicts matched expectations. A planned FAIL verifies rejection.'
    if n==5:
        for i,h in enumerate(r["hypotheses"]):
            y=274+182*i
            rect(48,y,1184,174)
            text(72,y+36,str(i+1)+"    "+h["title"],23,TEAL,True)
            for j,(tag,k) in enumerate([("SUPPORT","support"),("LIMIT / AGAINST","counter"),("VERIFY","review")]):
                text(72,y+77+j*36,tag,16,MUTED,True)
                text(295,y+77+j*36,h[k],20,width=910)
        if not r["hypotheses"]:
            text(72,390,"No failed clause to investigate. Review completeness.",26)
        foot="The ranking prioritizes direct evidence. An engineer must verify the explanation before closing the defect."
    text(52,690,foot,18,MUTED)
    parts.append("</svg>")
    return "".join(parts)
