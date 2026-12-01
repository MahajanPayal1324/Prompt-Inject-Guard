
from app.detection.heuristics import detect_suspicious_patterns
from app.detection.ml_classifier import classify_prompt


def analyze_prompt(prompt: str) -> dict:
    """Combine rule-based and ML detection with graceful fallback."""

    rule_result = detect_suspicious_patterns(prompt)
    ml_result = classify_prompt(prompt)

    rule_flagged = rule_result["verdict"] == "FLAG"

    ml_available = ml_result["available"]

    ml_flagged = (
        ml_available
        and ml_result["verdict"] == "FLAG"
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
        "ml_available": ml_available,
        "ml_error": ml_result["error"],
        "detection_reasons": reasons,
    }
