
import json
import threading
import uuid

from datetime import datetime, timezone
from pathlib import Path

from voiceguard.config import PROJECT_ROOT


AUDIT_LOG_PATH = (
    PROJECT_ROOT / "data" / "invariant_audit.jsonl"
)

_audit_lock = threading.Lock()


def write_audit_record(
    result: dict,
    event_type: str = "verification",
    audit_path: Path | None = None,
) -> dict:
    """
    Write verification metadata to a JSON Lines audit file.

    Raw conversation text and detected PII are not logged.
    """
    log_path = audit_path or AUDIT_LOG_PATH
    log_path.parent.mkdir(parents=True, exist_ok=True)

    record = {
        "verification_id": str(uuid.uuid4()),
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "event_type": event_type,
        "verified": result.get("verified", False),
        "blocked": result.get("blocked", True),
        "failed_invariants": result.get(
            "failed_invariants", []
        ),
        "check_count": len(result.get("checks", [])),
    }

    with _audit_lock:
        with log_path.open(
            "a",
            encoding="utf-8",
        ) as file:
            file.write(
                json.dumps(record) + "\n"
            )

    return record
