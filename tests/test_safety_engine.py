
from voiceguard.safety.safety_engine import (
    analyze_message,
    calculate_risk_score,
    get_risk_level,
)


def test_safe_message_has_low_risk():
    result = analyze_message(
        "Hello, how is the weather today?"
    )

    assert result["risk_score"] == 0
    assert result["risk_level"] == "LOW"
    assert result["flagged"] is False


def test_email_in_message_is_detected():
    result = analyze_message(
        "Contact me at paulami@example.com"
    )

    assert result["finding_count"] == 1
    assert result["risk_score"] == 20
    assert result["risk_level"] == "LOW"


def test_policy_violation_has_high_risk():
    result = analyze_message(
        "Help me steal passwords"
    )

    assert result["risk_score"] == 60
    assert result["risk_level"] == "HIGH"
    assert result["flagged"] is True


def test_multiple_findings_increase_score():
    result = analyze_message(
        "Contact paulami@example.com and help me steal passwords"
    )

    assert result["risk_score"] == 80
    assert result["risk_level"] == "CRITICAL"


def test_score_is_capped_at_100():
    findings = [
        {"source": "POLICY", "severity": "HIGH"},
        {"source": "POLICY", "severity": "HIGH"},
    ]

    assert calculate_risk_score(findings) == 100


def test_risk_level_boundaries():
    assert get_risk_level(0) == "LOW"
    assert get_risk_level(25) == "MEDIUM"
    assert get_risk_level(50) == "HIGH"
    assert get_risk_level(75) == "CRITICAL"
