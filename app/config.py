from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
VEHICLES_DIR = DATA_DIR / "vehicles"
DTC_DIR = DATA_DIR / "dtc"
CAN_DIR = DATA_DIR / "can_logs"
UDS_DIR = DATA_DIR / "uds_logs"

for directory in (VEHICLES_DIR, DTC_DIR, CAN_DIR, UDS_DIR):
    directory.mkdir(parents=True, exist_ok=True)
