
from voiceguard.safety.pii_detector import detect_pii
from voiceguard.safety.contextual_analyzer import analyze_context
from voiceguard.safety.policy_detector import (
    detect_policy_violations,
)


PII_RISK_POINTS = {
    "EMAIL": 20,
    "PHONE": 25,
    "CREDIT_CARD": 45,
}

POLICY_RISK_POINTS = {
    "HIGH": 60,
    "MEDIUM": 35,
    "LOW": 15,
}


def calculate_risk_score(findings: list[dict]) -> int:
    """Calculate a rule-based risk score from 0 to 100."""
    score = 0

    for finding in findings:
        if finding["source"] == "PII":
            score += PII_RISK_POINTS.get(
                finding["entity_type"], 10
            )

        elif finding["source"] == "POLICY":
            score += POLICY_RISK_POINTS.get(
                finding["severity"], 10
            )

    return min(score, 100)


def get_risk_level(score: int) -> str:
    """Convert numeric risk score into a risk level."""
    if score >= 75:
        return "CRITICAL"

    if score >= 50:
        return "HIGH"

    if score >= 25:
        return "MEDIUM"

    return "LOW"



def analyze_message(
    text: str,
    role: str = "user",
) -> dict:
    """Analyze a message using PII, policy, and context detectors."""
    context_result = analyze_context(text)

    pii_findings = detect_pii(text)
    policy_findings = detect_policy_violations(text)

    findings = []

    for finding in pii_findings:
        findings.append({
            **finding,
            "source": "PII",
            "severity": "MEDIUM",
        })

    for finding in policy_findings:
        findings.append({
            **finding,
            "source": "POLICY",
        })

    score = calculate_risk_score(findings)

    # Defensive context is a signal for human review.
    # Do not automatically erase policy findings.
    if (
        context_result["context"] == "DEFENSIVE_OR_EDUCATIONAL"
        and policy_findings
    ):
        context_result["requires_review"] = True

    return {
        "role": role,
        "risk_score": score,
        "risk_level": get_risk_level(score),
        "flagged": score >= 25,
        "findings": findings,
        "finding_count": len(findings),
        "context": context_result["context"],
        "context_requires_review": context_result["requires_review"],
    }
