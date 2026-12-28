from app.config import VEHICLES_DIR, DTC_DIR, CAN_DIR, UDS_DIR
from app.automotive.dtc_catalog import load_dtc_catalog
from app.automotive.can_log import load_can_csv, decode_obd_pid
from app.automotive.uds_session import load_uds_session, pair_request_response
import json

def validate():
    vehicles = json.loads((VEHICLES_DIR / "vehicle_master.json").read_text(encoding="utf-8"))
    assert {v["powertrain"] for v in vehicles} == {"ICE", "EV"}
    dtcs = load_dtc_catalog(DTC_DIR / "dtc_master.csv")
    assert len(dtcs) >= 5
    ice_frames = load_can_csv(CAN_DIR / "ice_obd_sample.csv")
    decoded = [decode_obd_pid(frame) for frame in ice_frames]
    decoded = [item for item in decoded if item]
    assert len(decoded) == 3
    assert decoded[0]["name"] == "engine_rpm" and decoded[0]["value"] == 1726
    messages = load_uds_session(UDS_DIR / "uds_session.json")
    assert len(pair_request_response(messages)) == 2
    print("Sample data validation passed.")

if __name__ == "__main__":
    validate()
