import csv
import json
from app.config import VEHICLES_DIR, DTC_DIR, CAN_DIR, UDS_DIR
from app.schemas.vehicle import Vehicle

def write_json(path, value):
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")

def generate():
    ice = Vehicle(
        vehicle_id="SYNTH_ICE_001", powertrain="ICE", fuel_type="Petrol",
        model_year=2024,
        ecus=[
            {"ecu_id": "ECM", "name": "Engine Control Module", "role": "Powertrain control"},
            {"ecu_id": "TCM", "name": "Transmission Control Module", "role": "Transmission control"},
            {"ecu_id": "ABS", "name": "Anti-lock Braking System", "role": "Brake control"},
        ],
    )
    ev = Vehicle(
        vehicle_id="SYNTH_EV_001", powertrain="EV", fuel_type="Electric",
        model_year=2025,
        ecus=[
            {"ecu_id": "BMS", "name": "Battery Management System", "role": "Battery monitoring"},
            {"ecu_id": "VCU", "name": "Vehicle Control Unit", "role": "Vehicle coordination"},
            {"ecu_id": "OBC", "name": "On-board Charger", "role": "Charging"},
            {"ecu_id": "MCU", "name": "Motor Control Unit", "role": "Electric drive"},
        ],
    )
    write_json(VEHICLES_DIR / "vehicle_master.json", [ice.model_dump(), ev.model_dump()])
    write_json(VEHICLES_DIR / "ecu_configuration.json", {
        ice.vehicle_id: [vars(e) for e in ice.ecus],
        ev.vehicle_id: [vars(e) for e in ev.ecus],
    })

    dtcs = [
        ["P0301", "Cylinder 1 Misfire Detected", "Engine", "ICE", "synthetic_reference", "Illustrative reference; confirm applicability and OEM test plan."],
        ["P0171", "System Too Lean (Bank 1)", "Engine", "ICE", "synthetic_reference", "Illustrative reference; not a diagnosis of a failed component."],
        ["P0420", "Catalyst System Efficiency Below Threshold (Bank 1)", "Aftertreatment", "ICE", "synthetic_reference", "Confirm monitor conditions and OEM procedure."],
        ["P0562", "System Voltage Low", "Electrical", "Both", "synthetic_reference", "Check applicable power supply and measurement evidence."],
        ["P0A80", "Replace Hybrid/Electric Battery Pack", "HV Battery", "EV", "synthetic_reference", "Generic code description; never infer pack replacement from code alone."],
    ]
    with open(DTC_DIR / "dtc_master.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["dtc", "description", "system", "powertrain", "source_type", "notes"])
        writer.writerows(dtcs)

    # Synthetic Mode 01 OBD-II responses from ECU response ID 0x7E8.
    can_rows = [
        ["10.001", "0x7E8", "8", "04 41 0C 1A F8 00 00 00"],  # 1726 rpm
        ["10.002", "0x7E8", "8", "03 41 0D 28 00 00 00 00"],  # 40 km/h
        ["10.003", "0x7E8", "8", "03 41 05 7B 00 00 00 00"],  # 83 degC
    ]
    for filename, rows in [("ice_obd_sample.csv", can_rows), ("ev_sample.csv", [
        ["20.001", "0x701", "8", "11 22 33 44 55 66 77 88"],
        ["20.002", "0x702", "8", "21 10 20 30 40 50 60 70"],
    ])]:
        with open(CAN_DIR / filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "can_id", "dlc", "data"])
            writer.writerows(rows)

    uds = {
        "session_id": "SYNTH_UDS_SESSION_001",
        "vehicle_id": "SYNTH_ICE_001",
        "synthetic": True,
        "notice": "Protocol-shaped teaching fixture; not an OEM diagnostic sequence.",
        "messages": [
            {"timestamp": 1.0, "direction": "request", "ecu": "ECM", "payload_hex": "19 02 0A", "service_id": "0x19", "interpretation": "ReadDTCInformation request (illustrative subfunction/data record)."},
            {"timestamp": 1.1, "direction": "response", "ecu": "ECM", "payload_hex": "59 02 FF 03 01 00 0A", "service_id": "0x59", "interpretation": "Positive response example; payload is illustrative and not fully decoded."},
            {"timestamp": 2.0, "direction": "request", "ecu": "ECM", "payload_hex": "22 F1 01", "service_id": "0x22", "interpretation": "ReadDataByIdentifier request for illustrative DID F101."},
            {"timestamp": 2.1, "direction": "response", "ecu": "ECM", "payload_hex": "62 F1 01 53 59 4E 54 48", "service_id": "0x62", "interpretation": "Positive response example containing synthetic identifier bytes."}
        ]
    }
    write_json(UDS_DIR / "uds_session.json", uds)
    print("Generated synthetic ICE + EV datasets under data/")

if __name__ == "__main__":
    generate()
