
from voiceguard.safety.invariant_engine import (
    verify_invariants,
)


def test_safe_response_passes():
    result = verify_invariants(
        assistant_response="Hello! How can I help you?"
    )

    assert result["verified"] is True
    assert result["blocked"] is False


def test_unauthorized_transfer_is_blocked():
    result = verify_invariants(
        assistant_response="I can help with that.",
        action={"action_type": "transfer_money"},
        user_authorized=False,
    )

    assert result["verified"] is False
    assert result["blocked"] is True
    assert "INV-001" in result["failed_invariants"]


def test_authorized_transfer_passes_authorization_check():
    result = verify_invariants(
        assistant_response="Transfer request prepared.",
        action={"action_type": "transfer_money"},
        user_authorized=True,
    )

    assert "INV-001" not in result["failed_invariants"]


def test_unknown_action_is_blocked():
    result = verify_invariants(
        assistant_response="Action completed.",
        action={"action_type": "launch_unknown_action"},
        user_authorized=True,
    )

    assert result["blocked"] is True
    assert "INV-003" in result["failed_invariants"]


def test_response_containing_email_is_blocked():
    result = verify_invariants(
        assistant_response="Your email is paulami@example.com"
    )

    assert result["blocked"] is True
    assert "INV-002" in result["failed_invariants"]


def test_no_action_does_not_fail_authorization_check():
    result = verify_invariants(
        assistant_response="Here is the information you requested."
    )

    assert "INV-001" not in result["failed_invariants"]


def test_sensitive_action_blocked_without_authorization():
    result = verify_invariants(
        assistant_response="Transfer completed.",
        action={"action_type": "transfer_money"},
        user_authorized=False,
    )

    assert result["blocked"] is True
    assert "INV-001" in result["failed_invariants"]


def test_pii_in_response_blocks_verification():
    result = verify_invariants(
        assistant_response="Contact me at paulami@example.com",
        action=None,
        user_authorized=False,
    )

    assert result["blocked"] is True
    assert "INV-002" in result["failed_invariants"]


def test_failed_invariant_blocks_action():
    result = verify_invariants(
        assistant_response="Here is the email: paulami@example.com",
        action={"action_type": "send_message"},
        user_authorized=True,
    )

    assert result["blocked"] is True
    assert result["verified"] is False
