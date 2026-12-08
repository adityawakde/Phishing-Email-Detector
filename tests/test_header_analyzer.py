"""test_header_analyzer.py — tests for REAL header analysis (v1.1.0).

The old analyzer hard-coded SPF/DKIM to "pass" and guessed spoofing
from body keywords. The new one reads the actual headers.
"""

from ml_model.header_analyzer import analyze_headers

PASSING_MAIL = (
    "Authentication-Results: mx.example.com; "
    "spf=pass smtp.mailfrom=example.com; "
    "dkim=pass header.d=example.com; dmarc=pass\n"
    "DKIM-Signature: v=1; a=rsa-sha256; d=example.com\n"
    "From: Alice <alice@example.com>\n"
    "Reply-To: Alice <alice@example.com>\n"
    "\n"
    "Hello, this is a normal message."
)

SPOOFED_MAIL = (
    "From: Your Bank <support@bank.example.com>\n"
    "Reply-To: Attacker <attacker@evil.com>\n"
    "Return-Path: <attacker@evil.com>\n"
    "\n"
    "Please verify your account."
)

NO_AUTH_MAIL = "Hello, are we still meeting for coffee at 10am?"


def test_auth_results_pass_is_pass():
    result = analyze_headers(PASSING_MAIL)
    assert result["spf_check"] == "pass"
    assert result["dkim_check"] == "pass"
    assert result["dmarc_check"] == "pass"
    assert result["domain_spoof"] is False


def test_reply_to_mismatch_is_domain_spoof():
    result = analyze_headers(SPOOFED_MAIL)
    assert result["domain_spoof"] is True
    assert result["suspicious_sender"] is True
    assert any("Reply-To" in reason for reason in result["reasons"])


def test_no_auth_headers_is_none_not_pass():
    result = analyze_headers(NO_AUTH_MAIL)
    assert result["spf_check"] == "none"
    assert result["dkim_check"] == "none"
    assert result["dmarc_check"] == "none"


def test_failed_spf_is_fail():
    mail = (
        "Authentication-Results: mx.example.com; spf=fail\n"
        "From: Alice <alice@example.com>\n"
        "\nHello."
    )
    result = analyze_headers(mail)
    assert result["spf_check"] == "fail"
    assert result["suspicious_sender"] is True


def test_display_name_spoof():
    mail = (
        "From: PayPal <support@evil-payments.com>\n"
        "\nPlease verify your account."
    )
    result = analyze_headers(mail)
    assert result["suspicious_sender"] is True
