"""header_analyzer.py — REAL email header analysis.

Reads the actual headers of the message (with Python's ``email``
library) instead of guessing from keywords in the body.

What it checks:
  * Authentication-Results / Received-SPF — the SPF, DKIM and DMARC
    results reported by the receiving mail server.
  * DKIM-Signature — whether the message claims a DKIM signature.
  * From vs Reply-To vs Return-Path — a mismatch is a classic
    spoofing signal (the reply goes somewhere the sender did not
    come from).
  * Display-name spoof — the display name claims a known brand
    (e.g. "PayPal") but the sender domain does not belong to it.

Values are "pass" / "fail" / "none" / "unknown":
  * "none" means the message carried no such header/result at all.
    A missing result is never reported as "pass".
"""

import re
from email import message_from_string
from email.utils import parseaddr

# Brands whose display name is commonly impersonated. The sender
# domain must contain the brand token, otherwise it is a spoof.
_KNOWN_BRANDS = (
    "paypal", "google", "microsoft", "apple", "amazon", "netflix",
    "facebook", "instagram", "hdfc", "sbi", "icici", "axis", "kotak",
    "hsbc", "chase", "citibank", "barclays", "outlook", "yahoo",
    "binance", "coinbase", "linkedin",
)


def _domain(address: str) -> str:
    """Return the lower-cased domain of an email address, or ''."""
    _, addr = parseaddr(address or "")
    addr = addr.strip().lower()
    if "@" not in addr:
        return ""
    return addr.rsplit("@", 1)[1].strip(">")


def _auth_result(auth_results: str, mechanism: str) -> str:
    """Extract e.g. spf=pass / dkim=fail / dmarc=pass from an
    Authentication-Results header. Returns pass/fail/none/unknown."""
    if not auth_results:
        return "none"
    match = re.search(
        rf"\b{mechanism}\s*=\s*(pass|fail|softfail|neutral|temperror|permerror|none)",
        auth_results,
        re.IGNORECASE,
    )
    if not match:
        return "none"
    value = match.group(1).lower()
    if value == "pass":
        return "pass"
    if value in ("fail", "permerror"):
        return "fail"
    if value == "none":
        return "none"
    return "unknown"


def analyze_headers(email_text: str):
    """Analyse the headers of *email_text* and return a dict with
    spf_check, dkim_check, dmarc_check, domain_spoof,
    suspicious_sender and a human-readable reasons list."""
    reasons = []
    spf_check = "none"
    dkim_check = "none"
    dmarc_check = "none"
    domain_spoof = False
    suspicious_sender = False

    if not isinstance(email_text, str) or not email_text.strip():
        return {
            "spf_check": "none",
            "dkim_check": "none",
            "dmarc_check": "none",
            "domain_spoof": False,
            "suspicious_sender": False,
            "reasons": ["No email content to analyse."],
        }

    try:
        msg = message_from_string(email_text)
    except Exception:
        msg = None

    if msg is None:
        return {
            "spf_check": "none",
            "dkim_check": "none",
            "dmarc_check": "none",
            "domain_spoof": False,
            "suspicious_sender": False,
            "reasons": ["Could not parse email headers."],
        }

    def header(name):
        value = msg.get(name)
        return value.strip() if value else ""

    auth_results = header("Authentication-Results")
    received_spf = header("Received-SPF")
    has_dkim_signature = bool(header("DKIM-Signature"))

    # --- SPF -------------------------------------------------------
    spf_check = _auth_result(auth_results, "spf")
    if spf_check == "none" and received_spf:
        if re.match(r"\s*pass\b", received_spf, re.IGNORECASE):
            spf_check = "pass"
        elif re.match(r"\s*(fail|softfail)\b", received_spf, re.IGNORECASE):
            spf_check = "fail"
        else:
            spf_check = "unknown"

    # --- DKIM ------------------------------------------------------
    dkim_check = _auth_result(auth_results, "dkim")
    if dkim_check == "none" and has_dkim_signature:
        # Signed, but no server result to verify it against.
        dkim_check = "unknown"

    # --- DMARC -----------------------------------------------------
    dmarc_check = _auth_result(auth_results, "dmarc")

    if spf_check == "fail":
        reasons.append("SPF check failed — the sending server is not "
                       "authorised for the sender domain.")
    if dkim_check == "fail":
        reasons.append("DKIM check failed — the message signature "
                       "does not match the sender domain.")
    if dmarc_check == "fail":
        reasons.append("DMARC check failed — the message failed the "
                       "domain owner's authentication policy.")
    if spf_check == "none" and dkim_check == "none" and dmarc_check == "none":
        reasons.append("No SPF, DKIM or DMARC results in the headers — "
                       "the sender could not be authenticated.")

    # --- From / Reply-To / Return-Path domain mismatch -------------
    from_header = header("From")
    reply_to = header("Reply-To")
    return_path = header("Return-Path")
    from_domain = _domain(from_header)
    reply_domain = _domain(reply_to)
    return_domain = _domain(return_path)

    for other_name, other_domain in (
        ("Reply-To", reply_domain),
        ("Return-Path", return_domain),
    ):
        if from_domain and other_domain and other_domain != from_domain:
            domain_spoof = True
            reasons.append(
                f"{other_name} domain ({other_domain}) does not match "
                f"From domain ({from_domain})."
            )

    # --- Display-name spoof ----------------------------------------
    display_name, _ = parseaddr(from_header)
    display_lower = (display_name or "").lower()
    for brand in _KNOWN_BRANDS:
        if brand in display_lower and brand not in from_domain:
            suspicious_sender = True
            reasons.append(
                f"Display name claims '{display_name.strip()}' but the "
                f"sender domain is '{from_domain or 'unknown'}'."
            )
            break

    if domain_spoof:
        suspicious_sender = True
    if spf_check == "fail" or dkim_check == "fail" or dmarc_check == "fail":
        suspicious_sender = True

    if not reasons:
        reasons.append("Header authentication passed and the sender "
                       "domains match.")

    return {
        "spf_check": spf_check,
        "dkim_check": dkim_check,
        "dmarc_check": dmarc_check,
        "domain_spoof": domain_spoof,
        "suspicious_sender": suspicious_sender,
        "reasons": reasons,
    }
