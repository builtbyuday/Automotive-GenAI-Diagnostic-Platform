"""Offline decoders for a deliberately limited set of trace formats."""
import csv
import io
import json
import re
from app.schemas.diagnostic import CANFrame, UDSMessage
from app.automotive.can_log import decode_obd_pid

NRC = {0x11:"Service not supported", 0x13:"Incorrect message length or format",
       0x22:"Conditions not correct", 0x31:"Request out of range", 0x78:"Response pending"}
# Explicit fixture mappings, not a universal UDS-to-OBD conversion.
MAP = {"030100":"P0301", "0A8000":"P0A80", "056200":"P0562"}


def dbc(text):
    messages = {}
    current = None
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("VERSION ", "BS_:", "BU_:")):
            continue
        m = re.fullmatch(r"BO_ (\d+) \w+: (\d) \w+", line)
        if m:
            key, length = map(int, m.groups())
            if key > 2047 or length > 8 or key in messages:
                raise ValueError("Invalid or duplicate DBC message")
            current = []
            messages[key] = (length, current)
            continue
        m = re.fullmatch(r'SG_ (\w+) : (\d+)\|(\d+)@1([+-]) \(([-.\d]+),([-.\d]+)\) \[[^\]]+\] "([^"]*)" \w+', line)
        if current is None or not m:
            raise ValueError("Unsupported DBC statement. Use the supplied Intel signal format.")
        name, bit, width, sign, scale, offset, unit = m.groups()
        bit, width = int(bit), int(width)
        if width < 1 or bit + width > length*8:
            raise ValueError("Signal outside frame")
        if len(current)>=16 or any(s[0]==name for s in current):
            raise ValueError("Too many or duplicate signals")
        current.append((name, bit, width, sign, float(scale), float(offset), unit))
    return messages


def frames(text):
    text = text.lstrip('\ufeff').strip()
    if text.startswith("timestamp,"):
        for r in csv.DictReader(io.StringIO(text)):
            yield CANFrame(float(r["timestamp"]), int(r["can_id"],0), int(r["dlc"]), r["data"]).validate_payload()
    else:
        for line in text.splitlines():
            if line.startswith(("date ", "base hex ", "//", "Begin Triggerblock", "End TriggerBlock")):
                continue
            t, channel, ident, direction, kind, length, *data = line.split()
            if channel != "1" or kind != "d" or direction not in ("Rx","Tx") or int(ident,16)>2047:
                raise ValueError("Expected classic CAN ASC channel 1, standard hex identifier")
            yield CANFrame(float(t), int(ident,16), int(length), " ".join(data)).validate_payload()


def decode(text, definition):
    mapping = dbc(definition)
    points = []
    unknown = count = 0
    last = -1
    for frame in frames(text):
        count += 1
        if count > 5000 or frame.timestamp < last:
            raise ValueError("Expected up to 5000 time-ordered CAN frames")
        last = frame.timestamp
        before = len(points)
        if frame.can_id in mapping:
            size, signals = mapping[frame.can_id]
            if size != frame.dlc:
                raise ValueError("DLC differs from DBC")
            raw = int.from_bytes(bytes.fromhex(frame.data), "little")
            for name, start, width, sign, scale, offset, unit in signals:
                value = raw >> start & ((1 << width)-1)
                if sign == "-" and value >= 1 << (width-1):
                    value -= 1 << width
                points.append([last, name, round(value*scale+offset, 5), unit])
        elif frame.can_id == 0x7E8:
            signal = decode_obd_pid(frame)
            if signal:
                data = bytes.fromhex(frame.data)
                if data[0] != (4 if data[2]==12 else 3):
                    raise ValueError("Inconsistent OBD single-frame length")
                points.append([last,signal["name"],signal["value"],signal["unit"]])
        unknown += before == len(points)
    if text.strip() and not count:
        raise ValueError("No CAN data rows")
    return dict(frames=count, unmapped=unknown, signals=points)


def session(text, vehicle, ecu):
    obj = json.loads(text)
    if obj["vehicle_id"] != vehicle or not obj["messages"]:
        raise ValueError("Session vehicle mismatch or empty session")
    pending, events, faults = {}, [], []
    previous = -1
    for row in obj["messages"]:
        msg = UDSMessage(**row)
        b = bytes.fromhex(msg.payload_hex)
        if msg.timestamp < previous:
            raise ValueError("Unordered session")
        previous = msg.timestamp
        if msg.ecu != ecu:
            continue
        if msg.direction == "request":
            if msg.ecu in pending or len(b)!=3 or not (b[:2]==b'\x19\x02' or b[0]==0x22):
                raise ValueError("Overlapping or unsupported UDS request")
            pending[ecu] = (b,previous)
            continue
        if ecu not in pending:
            raise ValueError("Unmatched response")
        req, start = pending[ecu]
        if b[0]==127 and len(b)==3 and b[1]==req[0]:
            result = f"NRC {b[2]:02X} · " + NRC.get(b[2],"Unknown")
        elif req[0]==25 and b[:2]==b'\x59\x02' and len(b)>=3 and (len(b)-3)%4==0:
            result = "DTC records"
            for i in range(3,len(b),4):
                raw = b[i:i+3].hex().upper()
                faults.append(dict(raw=raw,code=MAP.get(raw,"Unmapped"),status=f"0x{b[i+3]:02X}",time=previous))
        elif req[0]==34 and len(b)>3 and b[:3]==b'\x62'+req[1:]:
            result = "DID "+req[1:].hex().upper()+" · "+b[3:].hex(" ").upper()
        else:
            raise ValueError("Mismatched or malformed UDS response")
        events.append([start,req.hex(" ").upper(),result,round((previous-start)*1000,2)])
        if b!=bytes([127,req[0],120]):
            del pending[ecu]
    if pending or not events:
        raise ValueError("No complete exchange for selected ECU")
    return dict(events=events,faults=faults)
