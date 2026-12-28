import json
from pathlib import Path
from app.schemas.diagnostic import UDSMessage

def load_uds_session(path: str | Path) -> list[UDSMessage]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return [UDSMessage(**item) for item in payload["messages"]]

def pair_request_response(messages: list[UDSMessage]):
    """Pair adjacent request/response messages for the same ECU in this fixture."""
    pairs = []
    pending = None
    for message in messages:
        if message.direction == "request":
            pending = message
        elif pending and message.direction == "response" and message.ecu == pending.ecu:
            pairs.append((pending, message))
            pending = None
    return pairs
