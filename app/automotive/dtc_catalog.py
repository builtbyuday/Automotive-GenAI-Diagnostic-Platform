import csv
from pathlib import Path
from app.schemas.diagnostic import DTCRecord

def load_dtc_catalog(path: str | Path) -> list[DTCRecord]:
    records = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            records.append(DTCRecord(**row))
    return records

def find_dtc(records: list[DTCRecord], code: str, powertrain: str | None = None):
    matches = [r for r in records if r.dtc.upper() == code.upper()]
    if powertrain:
        matches = [r for r in matches if r.powertrain in (powertrain, "Both")]
    return matches
