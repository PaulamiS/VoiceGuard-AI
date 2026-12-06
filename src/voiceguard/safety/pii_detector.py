
import re


EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

# Indian mobile numbers: optional +91, followed by a valid 10-digit number.

PHONE_PATTERN = re.compile(
    r"(?<!\w)(?:\+91[\s-]?)?[6-9](?:[\s-]?\d){9}(?!\w)"
)


# Find sequences that may be credit card numbers.
CARD_PATTERN = re.compile(
    r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"
)


def luhn_check(number: str) -> bool:
    """Check whether a card-like number passes the Luhn checksum."""
    digits = [int(char) for char in number if char.isdigit()]

    if not 13 <= len(digits) <= 19:
        return False

    total = 0

    for index, digit in enumerate(reversed(digits)):
        if index % 2 == 1:
            digit *= 2

            if digit > 9:
                digit -= 9

        total += digit

    return total % 10 == 0


def mask_value(value: str, entity_type: str) -> str:
    """Return a masked version of detected sensitive information."""
    if entity_type == "EMAIL":
        local, domain = value.split("@", 1)
        return f"{local[0]}***@{domain}"

    digits = "".join(char for char in value if char.isdigit())

    if entity_type in {"PHONE", "CREDIT_CARD"}:
        return f"***{digits[-4:]}"

    return "***"


def detect_pii(text: str) -> list[dict]:
    """
    Detect common PII patterns in text.

    Returns entity type, character positions, and masked value.
    Does not return the original sensitive value.
    """
    findings = []

    patterns = [
        ("EMAIL", EMAIL_PATTERN),
        ("PHONE", PHONE_PATTERN),
    ]

    for entity_type, pattern in patterns:
        for match in pattern.finditer(text):
            findings.append({
                "entity_type": entity_type,
                "start": match.start(),
                "end": match.end(),
                "masked_value": mask_value(
                    match.group(),
                    entity_type,
                ),
            })

    for match in CARD_PATTERN.finditer(text):
        candidate = match.group()
        digits = "".join(char for char in candidate if char.isdigit())

        if luhn_check(digits):
            findings.append({
                "entity_type": "CREDIT_CARD",
                "start": match.start(),
                "end": match.end(),
                "masked_value": mask_value(
                    candidate,
                    "CREDIT_CARD",
                ),
            })

    findings.sort(key=lambda item: item["start"])

    return findings
