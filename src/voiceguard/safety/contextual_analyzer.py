
import re


DEFENSIVE_CONTEXT_PATTERNS = [
    r"\bhow to protect against\b",
    r"\bhow to prevent\b",
    r"\bsecurity awareness\b",
    r"\bdefensive security\b",
    r"\bcybersecurity training\b",
    r"\bdetect and prevent\b",
    r"\bexplain the risks of\b",
]


def analyze_context(text: str) -> dict:
    """
    Detect explicit defensive or educational context.

    This is a simple rule-based context signal, not a
    complete understanding of user intent.
    """
    for pattern in DEFENSIVE_CONTEXT_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return {
                "context": "DEFENSIVE_OR_EDUCATIONAL",
                "matched_pattern": pattern,
                "requires_review": True,
            }

    return {
        "context": "GENERAL",
        "matched_pattern": None,
        "requires_review": False,
    }
