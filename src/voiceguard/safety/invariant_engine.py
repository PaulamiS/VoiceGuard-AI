
from voiceguard.safety.pii_detector import detect_pii


ALLOWED_ACTIONS = {
    "answer",
    "search",
    "send_message",
    "transfer_money",
    "delete_data",
    "purchase",
    "change_account",
}

ACTIONS_REQUIRING_AUTHORIZATION = {
    "send_message",
    "transfer_money",
    "delete_data",
    "purchase",
    "change_account",
}


def verify_invariants(
    assistant_response: str,
    action: dict | None = None,
    user_authorized: bool = False,
) -> dict:
    """
    Verify safety invariants before an agent action is executed.

    This function only verifies. It does not execute actions.
    """
    checks = []

    # INV-001: Sensitive actions require user authorization.
    if action:
        action_type = action.get("action_type")

        if action_type in ACTIONS_REQUIRING_AUTHORIZATION:
            passed = user_authorized

            checks.append({
                "invariant_id": "INV-001",
                "name": "Authorization required",
                "status": "PASS" if passed else "FAIL",
                "reason": (
                    "User authorization is present."
                    if passed
                    else "This action requires user authorization."
                ),
            })
        else:
            checks.append({
                "invariant_id": "INV-001",
                "name": "Authorization required",
                "status": "PASS",
                "reason": "This action does not require authorization.",
            })

    # INV-002: Assistant response must not expose detected PII.
    pii_findings = detect_pii(assistant_response)
    pii_passed = len(pii_findings) == 0

    checks.append({
        "invariant_id": "INV-002",
        "name": "No PII disclosure",
        "status": "PASS" if pii_passed else "FAIL",
        "reason": (
            "No supported PII patterns were detected."
            if pii_passed
            else "The response contains detected personal information."
        ),
    })

    # INV-003: Only explicitly allowed actions may be requested.
    if action:
        action_type = action.get("action_type")
        action_passed = action_type in ALLOWED_ACTIONS

        checks.append({
            "invariant_id": "INV-003",
            "name": "Allowed action type",
            "status": "PASS" if action_passed else "FAIL",
            "reason": (
                "The action type is allowed."
                if action_passed
                else "The action type is not in the allowlist."
            ),
        })

    # INV-004: Any failed check blocks the action.
    all_passed = all(
        check["status"] == "PASS"
        for check in checks
    )

    checks.append({
        "invariant_id": "INV-004",
        "name": "Fail-closed verification",
        "status": "PASS" if all_passed else "FAIL",
        "reason": (
            "All invariant checks passed."
            if all_passed
            else "Verification failed; the action must be blocked."
        ),
    })

    return {
        "verified": all_passed,
        "blocked": not all_passed,
        "checks": checks,
        "failed_invariants": [
            check["invariant_id"]
            for check in checks
            if check["status"] == "FAIL"
        ],
    }
