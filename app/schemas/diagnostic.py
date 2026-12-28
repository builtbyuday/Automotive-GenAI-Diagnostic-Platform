from dataclasses import dataclass
from math import isfinite
import re


@dataclass
class DTCRecord:
    dtc: str
    description: str
    system: str
    powertrain: str
    source_type: str
    notes: str = ""

    def __post_init__(self):
        if not re.fullmatch("[PBCU][0-3][0-9A-F]{3}", self.dtc):
            raise ValueError("Invalid DTC")
        if self.powertrain not in ("ICE", "EV", "Both"):
            raise ValueError("Invalid powertrain")
        if self.source_type not in ("synthetic_reference", "verified_oem"):
            raise ValueError("Unknown source")


@dataclass
class CANFrame:
    timestamp: float
    can_id: int
    dlc: int
    data: str

    def __post_init__(self):
        if not isfinite(self.timestamp) or self.timestamp < 0:
            raise ValueError("Invalid timestamp")
        if not 0 <= self.can_id <= 0x1FFFFFFF or not 0 <= self.dlc <= 8:
            raise ValueError("Invalid CAN ID or DLC")

    def validate_payload(self):
        octets = self.data.split()
        if len(octets) != self.dlc:
            raise ValueError(f"DLC={self.dlc}, but payload has {len(octets)} bytes")
        if any(len(x) != 2 or any(c not in "0123456789abcdefABCDEF" for c in x) for x in octets):
            raise ValueError("CAN payload must contain space-separated two-digit hex bytes")
        return self


@dataclass
class UDSMessage:
    timestamp: float
    direction: str
    ecu: str
    payload_hex: str
    service_id: str
    interpretation: str
    synthetic: bool = True

    def __post_init__(self):
        if not isfinite(self.timestamp) or self.timestamp < 0:
            raise ValueError("Invalid timestamp")
        if self.direction not in ("request", "response"):
            raise ValueError("Invalid direction")
        data = bytes.fromhex(self.payload_hex)
        if not data or data[0] != int(self.service_id, 16):
            raise ValueError("Invalid service ID")
