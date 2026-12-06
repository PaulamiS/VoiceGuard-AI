
import json
import logging
from collections import Counter

from fastapi import APIRouter

from voiceguard.safety.audit_logger import AUDIT_LOG_PATH


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/safety",
    tags=["Audit Dashboard"],
)


@router.get("/dashboard-invariants")
def get_dashboard_invariants():
    """Return a summary of existing invariant audit records."""

    total_verifications = 0
    total_checks = 0
    total_blocked = 0
    total_violations = 0
    violation_counts = Counter()

    if not AUDIT_LOG_PATH.exists():
        return {
            "total_verifications": 0,
            "total_checks": 0,
            "total_blocked": 0,
            "total_violations": 0,
            "violation_counts": {},
        }

    try:
        with AUDIT_LOG_PATH.open("r", encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue

                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    logger.warning("Skipping invalid audit log line")
                    continue

                total_verifications += 1
                total_checks += record.get("check_count", 0)

                if record.get("blocked", True):
                    total_blocked += 1

                failed_invariants = record.get(
                    "failed_invariants", []
                )

                if not isinstance(failed_invariants, list):
                    continue

                total_violations += len(failed_invariants)

                for invariant in failed_invariants:
                    if isinstance(invariant, str):
                        name = invariant
                    elif isinstance(invariant, dict):
                        name = (
                            invariant.get("invariant_id")
                            or invariant.get("id")
                            or invariant.get("name")
                            or "UNKNOWN"
                        )
                    else:
                        name = "UNKNOWN"

                    violation_counts[name] += 1

    except OSError:
        logger.exception("Unable to read invariant audit log")

        return {
            "error": "Unable to read audit history",
            "total_verifications": total_verifications,
            "total_checks": total_checks,
            "total_blocked": total_blocked,
            "total_violations": total_violations,
            "violation_counts": dict(violation_counts),
        }

    return {
        "total_verifications": total_verifications,
        "total_checks": total_checks,
        "total_blocked": total_blocked,
        "total_violations": total_violations,
        "violation_counts": dict(violation_counts),
    }
