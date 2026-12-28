"""Rebuild original, synthetic evidence fixtures with Inkscape and Tesseract."""
from pathlib import Path
import subprocess
import hashlib
import json
p=Path("data/intelligence")
cache={}
for v,ecu,value in [("ICE","ECM","F102"),("EV","BMS","160 %")]:
    for kind in ["screen","wiring"]:
        key=v+"-"+kind
        title="Parameter readout" if kind=="screen" else "Harness record"
        if kind=="screen":
            body=f'''<text x="60" y="183">Requested DID: {value}</text><text x="60" y="267">Result: NRC 31</text>''' if v=="ICE" else f'''<text x="60" y="183">Displayed charge: {value}</text><text x="60" y="267">Raw byte: A0</text>'''
        else:
            body=f'''<path d="M100 208 H848" stroke="#0b8274" stroke-width="7"/>
            <circle cx="100" cy="208" r="10"/><circle cx="848" cy="208" r="10"/>
            <text x="60" y="159">{ecu}</text><text x="710" y="159">X{14 if v=='ICE' else 52}</text>
            <text x="60" y="290">Circuit: L{21 if v=='ICE' else 44}</text>'''
        svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="420"><rect width="960" height="420" fill="white"/>
        <g font-family="DejaVu Sans" font-size="42" fill="#112c42"><text x="60" y="70">{ecu}    /    {title}</text>
        {body}<text x="60" y="384" font-size="25">SYNTHETIC TRAINING    /    {v}-A    /    4.2</text></g></svg>'''
        (p/(key+".svg")).write_text(svg)
        file=p/(key+".png")
        subprocess.run(["inkscape",str(p/(key+".svg")),"-o",str(file)],check=True)
        text=subprocess.check_output(["tesseract",str(file),"stdout","--psm","6"],text=True)
        cache[hashlib.sha256(file.read_bytes()).hexdigest()]=text
(p/"ocr.json").write_text(json.dumps(cache,indent=2))
