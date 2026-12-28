"""Offline catalog interchange. Restricted, documented training profile only."""
from pathlib import Path
from xml.etree import ElementTree as ET
import io
import json
import zipfile
import math
from app.config import DATA_DIR
from app.service import sample

BASE=DATA_DIR/"enterprise"


def read_xml(data):
    if len(data)>500000 or b"\0" in data or b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise ValueError("Use a small UTF-8 XML without document declarations")
    root=ET.fromstring(data.decode("utf-8-sig"))
    for e in root.iter():
        e.tag=e.tag.split("}")[-1]
    return root


def parse_odx(data):
    if len(data)>1500000:
        raise ValueError("File too large")
    if data.startswith(b"PK"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            files=[e for e in z.infolist() if e.filename.lower().endswith((".odx-d",".odx"))]
            if len(files)!=1 or files[0].file_size>500000:
                raise ValueError("Expected one small diagnostic layer")
            data=z.read(files[0])
    root=read_xml(data)
    def one(node,path):
        rows=node.findall(path)
        if len(rows)!=1:
            raise ValueError("Unsupported or ambiguous ODX training profile")
        return rows[0]
    layer=one(root,".//ECU-VARIANT")
    service=one(layer,".//DIAG-SERVICE")
    request=one(layer,".//REQUEST")
    if one(service,"REQUEST-REF").get("ID-REF")!=request.attrib["ID"]:
        raise ValueError("Request reference mismatch")
    sid=int(one(request,".//PARAM[@SEMANTIC='SERVICE-ID']/CODED-VALUE").text)
    did=int(one(request,".//PARAM[@SEMANTIC='ID']/CODED-VALUE").text)
    coeff=one(layer,".//COMPU-RATIONAL-COEFFS")
    a,b=[float(e.text) for e in coeff.findall("COMPU-NUMERATOR/V")]
    denominator=float(one(coeff,"COMPU-DENOMINATOR/V").text)
    if (sid!=34 or not 0<=did<=65535 or not denominator or
            not all(math.isfinite(v) for v in (a,b,denominator))):
        raise ValueError("Invalid diagnostic specification")
    return dict(variant=one(layer,"SHORT-NAME").text,did=f"{did:04X}",scale=b/denominator,offset=a/denominator)


def compare(s,data):
    fields=parse_odx(data)
    return [dict(field=k,expected=s[k],observed=v,ok=s[k]==v) for k,v in fields.items()]


def requirements(vehicle):
    s=sample(vehicle)["requirement"]
    obj=json.loads((BASE/(vehicle+".json")).read_text(encoding="utf8"))
    req=read_xml((BASE/(vehicle+".reqif")).read_bytes())
    ref=req.find(".//SPEC-OBJECT")
    pdx=(BASE/(vehicle+".pdx")).read_bytes()
    return dict(item=obj,trace_id=ref.attrib["IDENTIFIER"],checks=compare(s,pdx),
                matches=obj["fields"]==s and ref.attrib["IDENTIFIER"]==s["id"]+"@"+s["revision"])


def build():
    BASE.mkdir(exist_ok=True)
    for v in ("ICE","EV"):
        case=sample(v)
        s=case["requirement"]
        tag=s["id"]+"@"+s["revision"]
        title=f'{s["label"]} expects {s["did"]} within {s["limit_ms"]} ms'
        (BASE/(v+".json")).write_text(json.dumps(dict(key=tag,title=title,fields=s),indent=2))
        (BASE/(v+".reqif")).write_text(f'<REQ-IF><CORE-CONTENT><REQ-IF-CONTENT><SPEC-OBJECTS><SPEC-OBJECT IDENTIFIER="{tag}" LONG-NAME="{title}"/></SPEC-OBJECTS></REQ-IF-CONTENT></CORE-CONTENT></REQ-IF>')
        xml=f'''<ODX MODEL-VERSION="2.2.0"><DIAG-LAYER-CONTAINER ID="D"><ECU-VARIANTS>
<ECU-VARIANT ID="V"><SHORT-NAME>{s["variant"]}</SHORT-NAME>
<DIAG-COMMS><DIAG-SERVICE ID="READ"><REQUEST-REF ID-REF="R"/></DIAG-SERVICE></DIAG-COMMS>
<REQUESTS><REQUEST ID="R"><PARAMS><PARAM SEMANTIC="SERVICE-ID"><CODED-VALUE>34</CODED-VALUE></PARAM>
<PARAM SEMANTIC="ID"><CODED-VALUE>{int(s["did"],16)}</CODED-VALUE></PARAM></PARAMS></REQUEST></REQUESTS>
<DIAG-DATA-DICTIONARY-SPEC><DATA-OBJECT-PROPS><DATA-OBJECT-PROP ID="VALUE"><COMPU-METHOD>
<COMPU-INTERNAL-TO-PHYS><COMPU-SCALES><COMPU-SCALE><COMPU-RATIONAL-COEFFS>
<COMPU-NUMERATOR><V>{s["offset"]}</V><V>{s["scale"]}</V></COMPU-NUMERATOR>
<COMPU-DENOMINATOR><V>1</V></COMPU-DENOMINATOR></COMPU-RATIONAL-COEFFS></COMPU-SCALE></COMPU-SCALES>
</COMPU-INTERNAL-TO-PHYS></COMPU-METHOD></DATA-OBJECT-PROP></DATA-OBJECT-PROPS></DIAG-DATA-DICTIONARY-SPEC>
</ECU-VARIANT></ECU-VARIANTS></DIAG-LAYER-CONTAINER></ODX>'''
        (BASE/(v+".odx-d")).write_text(xml)
        with zipfile.ZipFile(BASE/(v+".pdx"),"w",zipfile.ZIP_DEFLATED) as z:
            z.writestr(v+".odx-d",xml)
        if v=="EV":
            case["tool"][0]["display"]=80
            (BASE/"EV-discrepancy.odx-d").write_text(xml.replace("<V>0.5</V>","<V>1</V>"))
        else:
            case["session"]["messages"][5]["payload_hex"]="22 F1 01"
            case["session"]["messages"][6].update(payload_hex="62 F1 01 42",service_id="0x62")
            case["tool"][1]["display"]=66
        case["session"]["session_id"]+="-RETEST"
        for action in case["tool"]:
            action["session_id"]=case["session"]["session_id"]
        (BASE/(v+"-retest.json")).write_text(json.dumps(case,indent=2))

if __name__=="__main__":
    build()
