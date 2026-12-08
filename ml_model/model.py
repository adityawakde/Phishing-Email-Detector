"""model.py — thin wrapper around ml_model.predict.

Kept for backward compatibility with code that imported
``predict_email`` from here. Loading is lazy and path-relative
(see predict.py), so importing this module never crashes when
the model files are missing.
"""

from ml_model.predict import predict_email as _predict_email


def predict_email(text: str):
    """Return "Phishing" or "Safe" for *text* (string, as before)."""
    return _predict_email(text)["label"]
