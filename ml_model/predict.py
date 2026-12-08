"""predict.py — ML prediction for a single email.

Loads the trained model + TF-IDF vectorizer lazily, from paths relative
to this file (not the current working directory), so it works no matter
where the process was started from. A missing model file raises a clear
FileNotFoundError instead of crashing on import.
"""

from pathlib import Path

import joblib

_MODEL_DIR = Path(__file__).resolve().parent
_MODEL_PATH = _MODEL_DIR / "phishing_model.pkl"
_VECTORIZER_PATH = _MODEL_DIR / "vectorizer.pkl"

_model = None
_vectorizer = None


def _load():
    global _model, _vectorizer
    if _model is not None and _vectorizer is not None:
        return _model, _vectorizer
    if not _MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {_MODEL_PATH}. "
            "Run ml_model/train_real.py to train it first."
        )
    if not _VECTORIZER_PATH.exists():
        raise FileNotFoundError(
            f"Trained vectorizer not found: {_VECTORIZER_PATH}. "
            "Run ml_model/train_real.py to train it first."
        )
    _model = joblib.load(_MODEL_PATH)
    _vectorizer = joblib.load(_VECTORIZER_PATH)
    return _model, _vectorizer


def predict_email(text: str):
    """
    Predict if email is phishing or safe using ML model.

    Returns a dict with:
        label: "Phishing" or "Safe"
        confidence: probability of the predicted class, 0-100
        phishing_probability: probability of class 1 (phishing), 0-1.
            Use this (not confidence) for signed scoring: a Safe
            prediction must lower the hybrid risk, not raise it.
    """
    model, vectorizer = _load()
    vec = vectorizer.transform([text])
    prediction = model.predict(vec)[0]
    proba = model.predict_proba(vec)[0]
    classes = list(model.classes_)
    if 1 in classes:
        phishing_probability = float(proba[classes.index(1)])
    else:  # pragma: no cover - model was trained with classes [0, 1]
        phishing_probability = float(proba.max()) if int(prediction) == 1 else 0.0
    probability = float(proba.max())

    label = "Phishing" if prediction == 1 else "Safe"

    return {
        "label": label,
        "confidence": float(round(probability * 100, 2)),
        "phishing_probability": float(round(phishing_probability, 4)),
    }
