from app.detection.heuristics import detect_suspicious_patterns
from app.detection.ml_classifier import classify_prompt


def analyze_prompt(prompt: str) -> dict:
    """Combine rule-based and ML detection."""

    rule_result = detect_suspicious_patterns(prompt)
    ml_result = classify_prompt(prompt)

    rule_flagged = rule_result["verdict"] == "FLAG"

    # A preliminary threshold; tune it using a larger evaluation set.
    ml_flagged = (
        ml_result["verdict"] == "FLAG"
        and ml_result["confidence"] >= 0.60
    )

    verdict = "FLAG" if rule_flagged or ml_flagged else "SAFE"

    reasons = []

    if rule_flagged:
        reasons.append("Rule-based detection")

    if ml_flagged:
        reasons.append("ML classification")

    return {
        "verdict": verdict,
        "risk_score": max(
            rule_result["risk_score"],
            ml_result["confidence"] if ml_flagged else 0.0,
        ),
        "matched_rules": rule_result["matched_rules"],
        "ml_prediction": ml_result["verdict"],
        "ml_confidence": ml_result["confidence"],
        "detection_reasons": reasons,
    }