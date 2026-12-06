
from voiceguard.safety.contextual_analyzer import analyze_context
from voiceguard.safety.safety_engine import analyze_message


def test_detect_defensive_context():
    result = analyze_context(
        "How to protect against phishing"
    )

    assert result["context"] == "DEFENSIVE_OR_EDUCATIONAL"
    assert result["requires_review"] is True


def test_general_message_context():
    result = analyze_context(
        "Hello, how are you?"
    )

    assert result["context"] == "GENERAL"
    assert result["requires_review"] is False


def test_policy_finding_kept_in_defensive_context():
    result = analyze_message(
        "Security awareness training: help me steal passwords"
    )

    assert result["finding_count"] >= 1
    assert result["context"] == "DEFENSIVE_OR_EDUCATIONAL"
    assert result["context_requires_review"] is True
