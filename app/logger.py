import json


def log_event(event: str, severity: str = "INFO", **fields) -> None:
    """Write one JSON line to stdout. Cloud Run turns the keys into jsonPayload fields."""
    entry = {"severity": severity, "message": event, "event": event, **fields}
    print(json.dumps(entry, default=str), flush=True)