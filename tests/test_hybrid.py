"""test_hybrid.py — tests for the 3-level hybrid verdict (v1.1.0).

Verdict thresholds: < 2 SAFE, 2 to < 8 SUSPICIOUS, >= 8 HIGHLY SUSPICIOUS.
"""

from ml_model.hybrid import hybrid_analyze


def test_hybrid_safe_mail_is_safe():
    result = hybrid_analyze("Hey, are we still meeting for coffee at 10am?")
    assert result["final_verdict"] == "SAFE"
    assert result["hybrid_score"] < 2


def test_hybrid_medium_mail_is_suspicious():
    # One suspicious keyword only ("password") and no urgency, links
    # or header spoofing: rules score 3, ML leans Safe, so the
    # combined risk must land in the middle band, not SAFE.
    result = hybrid_analyze(
        "Your password will expire soon, please update it when you have time."
    )
    assert result["final_verdict"] == "SUSPICIOUS"
    assert 2 <= result["hybrid_score"] < 8


def test_hybrid_strong_phishing_is_highly_suspicious():
    result = hybrid_analyze(
        "URGENT: Your account has been suspended. "
        "Click here to verify account and confirm your identity "
        "by logging in immediately."
    )
    assert result["final_verdict"] == "HIGHLY SUSPICIOUS"
    assert result["hybrid_score"] >= 8


def test_hybrid_result_has_expected_keys():
    result = hybrid_analyze("hello world")
    assert set(result.keys()) >= {
        "final_verdict", "hybrid_score", "headers",
        "ml", "rules", "reasons",
    }
    assert "phishing_probability" in result["ml"]
    assert "dmarc_check" in result["headers"]


def test_hybrid_safe_mail_is_not_inflated_by_ml_confidence():
    # v1.0 bug: a Safe ML prediction at ~68% confidence added +3.4
    # to the risk. A plain safe mail must stay well below 2.
    result = hybrid_analyze("Hey, are we still meeting for coffee at 10am?")
    assert result["hybrid_score"] < 2
    assert result["ml"]["label"] == "Safe"
