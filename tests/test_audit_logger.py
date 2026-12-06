
import json

from voiceguard.safety.audit_logger import (
    write_audit_record,
)


def test_audit_record_is_written(tmp_path):
    log_path = tmp_path / "audit.jsonl"

    result = {
        "verified": True,
        "blocked": False,
        "failed_invariants": [],
        "checks": [
            {"invariant_id": "INV-002", "status": "PASS"}
        ],
    }

    record = write_audit_record(
        result,
        event_type="test",
        audit_path=log_path,
    )

    assert log_path.exists()
    assert record["verified"] is True
    assert record["event_type"] == "test"

    saved_record = json.loads(
        log_path.read_text(encoding="utf-8").strip()
    )

    assert saved_record["verification_id"]
    assert saved_record["check_count"] == 1


def test_audit_does_not_store_message_content(tmp_path):
    log_path = tmp_path / "audit.jsonl"

    result = {
        "verified": False,
        "blocked": True,
        "failed_invariants": ["INV-002"],
        "checks": [],
        "message": "Sensitive message paulami@example.com",
    }

    write_audit_record(
        result,
        audit_path=log_path,
    )

    saved_text = log_path.read_text(encoding="utf-8")

    assert "paulami@example.com" not in saved_text
    assert "Sensitive message" not in saved_text


def test_multiple_audit_records_append(tmp_path):
    log_path = tmp_path / "audit.jsonl"

    write_audit_record(
        {"verified": True, "blocked": False, "checks": []},
        audit_path=log_path,
    )

    write_audit_record(
        {"verified": False, "blocked": True, "checks": []},
        audit_path=log_path,
    )

    lines = log_path.read_text(encoding="utf-8").splitlines()

    assert len(lines) == 2
