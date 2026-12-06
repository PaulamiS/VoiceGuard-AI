
from voiceguard.safety.invariant_engine import verify_invariants


def verify_conversation(
    messages: list[dict],
    actions: list[dict] | None = None,
) -> dict:
    """
    Verify invariant rules across a conversation.

    Checks assistant messages for detected PII and verifies
    each requested action. Does not execute any action.
    """
    all_checks = []

    # Check every assistant message for PII disclosure.
    for index, message in enumerate(messages):
        role = message.get("role", "")
        content = message.get("content", "")

        if role == "assistant":
            result = verify_invariants(
                assistant_response=content,
            )

            for check in result["checks"]:
                if check["invariant_id"] == "INV-002":
                    all_checks.append({
                        **check,
                        "message_index": index,
                    })

    # Verify each action request.
    for index, action in enumerate(actions or []):
        result = verify_invariants(
            assistant_response="",
            action=action,
            user_authorized=action.get(
                "user_authorized",
                False,
            ),
        )

        for check in result["checks"]:
            if check["invariant_id"] != "INV-002":
                all_checks.append({
                    **check,
                    "action_index": index,
                })

    failed_invariants = [
        check["invariant_id"]
        for check in all_checks
        if check["status"] == "FAIL"
    ]

    return {
        "verified": len(failed_invariants) == 0,
        "blocked": len(failed_invariants) > 0,
        "checks": all_checks,
        "failed_invariants": sorted(set(failed_invariants)),
        "message_count": len(messages),
        "action_count": len(actions or []),
    }
