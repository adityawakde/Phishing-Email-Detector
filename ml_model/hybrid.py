"""hybrid.py — hybrid detection: rules + ML + real header checks.

Verdict levels (hybrid_score):
    < 2        -> SAFE
    2 to < 8   -> SUSPICIOUS
    >= 8       -> HIGHLY SUSPICIOUS

Scoring (fixed in v1.1.0):
    risk = rule score
         + (phishing_probability - 0.5) * 10   # signed: a Safe ML
         + header penalties                    # prediction lowers risk
    A Safe ML prediction no longer adds risk the way the old
    ``confidence / 20`` formula did.
"""

from phishing_detector.detector import analyze_email
from ml_model.predict import predict_email
from ml_model.header_analyzer import analyze_headers
from ml_model.email_parser import parse_email


def hybrid_analyze(text: str):
    parsed = parse_email(text)
    body = parsed["body"]

    rule_result = analyze_email(body)
    ml_result = predict_email(body)
    header_result = analyze_headers(text)

    phishing_prob = ml_result.get("phishing_probability")
    if phishing_prob is None:  # fallback for older-style ML results
        phishing_prob = (
            ml_result["confidence"] / 100.0
            if ml_result["label"] == "Phishing"
            else 1.0 - ml_result["confidence"] / 100.0
        )

    risk = rule_result["score"] + (phishing_prob - 0.5) * 10

    # Header penalties — only on real findings, never on "none".
    if header_result["domain_spoof"]:
        risk += 3
    if header_result["spf_check"] == "fail":
        risk += 2
    if header_result["dkim_check"] == "fail":
        risk += 2
    if header_result["dmarc_check"] == "fail":
        risk += 2

    risk = max(0.0, risk)

    if risk >= 8:
        verdict = "HIGHLY SUSPICIOUS"
    elif risk >= 2:
        verdict = "SUSPICIOUS"
    else:
        verdict = "SAFE"

    reasons = list(header_result.get("reasons", []))
    if rule_result.get("keyword_hits"):
        reasons.append(
            "Suspicious phrases found: "
            + ", ".join(sorted(rule_result["keyword_hits"]))
            + "."
        )
    if rule_result.get("pattern_hits"):
        reasons.append(
            f"Suspicious URL pattern found ({len(rule_result['pattern_hits'])})."
        )
    reasons.append(
        f"ML model says {ml_result['label']} "
        f"({ml_result['confidence']}% confidence)."
    )

    return {
        "final_verdict": verdict,
        "hybrid_score": round(risk, 2),
        "headers": header_result,
        "parsed_headers": parsed["headers"],
        "ml": ml_result,
        "rules": rule_result,
        "reasons": reasons,
    }
