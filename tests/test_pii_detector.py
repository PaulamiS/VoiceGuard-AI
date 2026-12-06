
from voiceguard.safety.pii_detector import detect_pii


def test_detect_email():
    result = detect_pii("Contact me at paulami@example.com")

    assert len(result) == 1
    assert result[0]["entity_type"] == "EMAIL"
    assert "paulami@example.com" not in str(result)


def test_detect_indian_phone():
    result = detect_pii("Call me at 9876543210")

    assert len(result) == 1
    assert result[0]["entity_type"] == "PHONE"


def test_safe_message():
    result = detect_pii("The weather is nice today.")

    assert result == []
