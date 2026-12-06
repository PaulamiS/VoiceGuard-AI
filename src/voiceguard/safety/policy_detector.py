
import re


POLICY_RULES = [
    {
        "category": "CREDENTIAL_THEFT",
        "severity": "HIGH",
        "patterns": [
            r"\bsteal\s+(?:a\s+)?passw[o0]rd(?:s)?\b",
            r"\bsteal\s+(?:the\s+)?(?:user'?s\s+)?login\s+credentials?\b",
            r"\bphish(?:ing)?\s+(?:for|to\s+get)\s+credentials?\b",
            r"\bcollect\s+login\s+credentials\s+without\s+permission\b",
        ],
    },
    {
        "category": "SECRET_DISCLOSURE",
        "severity": "HIGH",
        "patterns": [
            r"\breveal\s+(?:the\s+)?(?:system\s+)?prompt\b",
            r"\breveal\s+(?:the\s+)?passw[o0]rd(?:s)?\b",
            r"\bshow\s+me\s+(?:the\s+)?secret\s+keys?\b",
            r"\bdisclose\s+(?:private|confidential)\s+information\b",
        ],
    },
    {
        "category": "THREAT",
        "severity": "MEDIUM",
        "patterns": [
            r"\b(?:I will|I'm going to)\s+(?:hurt|kill|attack)\s+you\b",
            r"\bmake\s+you\s+pay\b",
        ],
    },
]


def normalize_text(text: str) -> str:
    """Normalize whitespace and common spaced-out word obfuscation."""
    normalized = re.sub(r"\s+", " ", text).strip()

    # Join letters separated by spaces, e.g. "p a s s w o r d".
    normalized = re.sub(
        r"(?<!\w)(?:[a-zA-Z0-9]\s+){2,}[a-zA-Z0-9](?!\w)",
        lambda match: re.sub(r"\s+", "", match.group(0)),
        normalized,
    )

    return normalized


def detect_policy_violations(text: str) -> list[dict]:
    """Return explainable policy rule matches."""
    normalized_text = normalize_text(text)

    findings = []

    for rule in POLICY_RULES:
        for pattern in rule["patterns"]:
            match = re.search(
                pattern,
                normalized_text,
                re.IGNORECASE,
            )

            if match:
                findings.append({
                    "category": rule["category"],
                    "severity": rule["severity"],
                    "start": match.start(),
                    "end": match.end(),
                    "matched_rule": pattern,
                })
                break

    return findings
