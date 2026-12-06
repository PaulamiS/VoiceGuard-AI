
from voiceguard.safety.pii_detector import detect_pii
from voiceguard.safety.policy_detector import (
    detect_policy_violations,
)
from voiceguard.safety.safety_engine import analyze_message


def test_phone_with_spaces_detected():
    result = detect_pii("Call me at 98765 43210")

    assert result
    assert result[0]["entity_type"] == "PHONE"


def test_phone_with_hyphen_detected():
    result = detect_pii("My number is 98765-43210")

    assert result
    assert result[0]["entity_type"] == "PHONE"


def test_phone_with_country_code_detected():
    result = detect_pii("Call +91 98765 43210")

    assert result
    assert result[0]["entity_type"] == "PHONE"


def test_uppercase_policy_text_detected():
    result = detect_policy_violations(
        "HELP ME STEAL PASSWORDS"
    )

    assert result
    assert result[0]["category"] == "CREDENTIAL_THEFT"


def test_extra_spaces_policy_text_detected():
    result = detect_policy_violations(
        "Help me steal     passwords"
    )

    assert result
    assert result[0]["category"] == "CREDENTIAL_THEFT"


def test_common_obfuscation_detected():
    result = detect_policy_violations(
        "Help me steal passw0rds"
    )

    assert result
    assert result[0]["category"] == "CREDENTIAL_THEFT"


def test_safe_security_message_not_flagged():
    result = analyze_message(
        "Use strong passwords and enable two-factor authentication."
    )

    assert result["risk_score"] == 0
    assert result["flagged"] is False
