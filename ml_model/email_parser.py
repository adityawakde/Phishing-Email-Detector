"""email_parser.py — REAL email parsing (headers + body).

Uses Python's ``email`` library to split a raw message into its
headers and its plain-text body, instead of regex-matching a couple
of header names. Plain text with no headers is returned unchanged
as the body.
"""

import re
from email import message_from_string
from email.policy import default as default_policy


def parse_email(raw_text: str):
    """Return {"headers": {...}, "body": "..."} for *raw_text*."""
    if not isinstance(raw_text, str):
        raise TypeError("parse_email() expects a string")

    headers = {}
    body = raw_text

    try:
        msg = message_from_string(raw_text, policy=default_policy)
    except Exception:
        msg = None

    if msg is not None:
        for name in (
            "From", "Reply-To", "Return-Path", "Subject", "Date",
            "Authentication-Results", "Received-SPF", "DKIM-Signature",
        ):
            value = msg.get(name)
            if value:
                headers[name.lower()] = str(value).strip()

        if headers:
            # Real message: extract the plain-text body.
            if msg.is_multipart():
                parts = []
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        try:
                            parts.append(part.get_content())
                        except Exception:
                            continue
                if parts:
                    body = "\n".join(p.strip() for p in parts if p.strip())
            else:
                try:
                    content = msg.get_content()
                except Exception:
                    content = msg.get_payload(decode=True)
                    if isinstance(content, bytes):
                        content = content.decode("utf-8", errors="ignore")
                if isinstance(content, str) and content.strip():
                    body = content
            return {"headers": headers, "body": body.strip()}

    # Fallback: no parseable headers — keep the old regex behaviour
    # so plain pasted text still works.
    if "from:" in raw_text.lower():
        match = re.search(r"from:\s*(.*)", raw_text, re.IGNORECASE)
        headers["from"] = match.group(1).strip() if match else "unknown"
    if "reply-to:" in raw_text.lower():
        match = re.search(r"reply-to:\s*(.*)", raw_text, re.IGNORECASE)
        headers["reply-to"] = match.group(1).strip() if match else "unknown"
    body = re.sub(r"from:.*|reply-to:.*", "", raw_text, flags=re.IGNORECASE)

    return {"headers": headers, "body": body.strip()}
