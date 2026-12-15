import json
MAX_MESSAGE = 1024 * 1024

def pack(data: dict) -> bytes:
    return (json.dumps(data, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")

def unpack(raw: bytes):
    if len(raw) > MAX_MESSAGE:
        raise ValueError("Message too large")
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Expected object")
    return data
