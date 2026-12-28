import csv
from pathlib import Path
from app.schemas.diagnostic import CANFrame

def load_can_csv(path: str | Path) -> list[CANFrame]:
    frames = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            frame = CANFrame(
                timestamp=float(row["timestamp"]),
                can_id=int(row["can_id"], 0),
                dlc=int(row["dlc"]),
                data=row["data"].strip(),
            )
            frame.validate_payload()
            frames.append(frame)
    return frames

def decode_obd_pid(frame: CANFrame):
    """Decode a small, explicitly limited set of synthetic OBD-II Mode 01 responses.

    Expected payload layout: [length, 41, PID, A, B, ...].
    This helper is not a general CAN/UDS decoder.
    """
    b = [int(x, 16) for x in frame.data.split()]
    if len(b) < 4 or b[1] != 0x41:
        return None
    pid = b[2]
    if pid == 0x0C and len(b) >= 5:  # Engine RPM = ((A*256)+B)/4
        return {"pid": "010C", "name": "engine_rpm", "value": ((b[3] * 256) + b[4]) / 4, "unit": "rpm"}
    if pid == 0x0D:  # Vehicle speed = A
        return {"pid": "010D", "name": "vehicle_speed", "value": b[3], "unit": "km/h"}
    if pid == 0x05:  # Coolant temperature = A - 40
        return {"pid": "0105", "name": "coolant_temperature", "value": b[3] - 40, "unit": "degC"}
    return None
