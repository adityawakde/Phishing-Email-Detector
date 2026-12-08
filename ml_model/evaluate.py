"""evaluate.py — evaluate the COMMITTED model, without retraining.

Loads ml_model/phishing_model.pkl + vectorizer.pkl, loads
dataset/Phishing_Email.csv, reproduces the same stratified 80/20
split used in train_real.py (test_size=0.2, random_state=42), and
reports accuracy, precision, recall, F1 and the confusion matrix
on the held-out test split. Results are printed and saved to
ml_model/metrics.json.

Run from anywhere: paths are resolved relative to the repo root.
"""

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

import joblib
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split

from ml_model.train_real import find_dataset

MODEL_PATH = REPO_ROOT / "ml_model" / "phishing_model.pkl"
VECTORIZER_PATH = REPO_ROOT / "ml_model" / "vectorizer.pkl"
METRICS_PATH = REPO_ROOT / "ml_model" / "metrics.json"


def main():
    dataset_path = find_dataset()
    print(f"📁 Dataset file: {dataset_path}")
    df = pd.read_csv(dataset_path)
    df = df[["Email Text", "Email Type"]].dropna()
    df.columns = ["text", "label"]
    df["label"] = df["label"].apply(
        lambda label: 0 if "safe" in str(label).lower() else 1
    )
    print(f"📊 Rows after dropna: {len(df)} "
          f"({int((df['label'] == 0).sum())} Safe, "
          f"{int((df['label'] == 1).sum())} Phishing)")

    _, X_test, _, y_test = train_test_split(
        df["text"], df["label"],
        test_size=0.2, random_state=42, stratify=df["label"],
    )

    if not MODEL_PATH.exists() or not VECTORIZER_PATH.exists():
        raise FileNotFoundError(
            "Trained model/vectorizer not found. "
            "Run ml_model/train_real.py first."
        )
    model = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)

    y_pred = model.predict(vectorizer.transform(X_test))
    cm = confusion_matrix(y_test, y_pred).tolist()
    metrics = {
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred)), 4),
        "recall": round(float(recall_score(y_test, y_pred)), 4),
        "f1": round(float(f1_score(y_test, y_pred)), 4),
        "confusion_matrix": cm,
        "confusion_matrix_labels": [
            ["True Safe, predicted Safe", "True Safe, predicted Phishing"],
            ["True Phishing, predicted Safe", "True Phishing, predicted Phishing"],
        ],
        "test_size": int(len(y_test)),
        "dataset_rows": int(len(df)),
        "split": "stratified 80/20, random_state=42",
        "model": "TF-IDF (max_features=5000) + LogisticRegression (max_iter=300)",
    }

    print("📏 Evaluation of the committed model (held-out test split):")
    print(f"   Accuracy:  {metrics['accuracy']}")
    print(f"   Precision: {metrics['precision']}")
    print(f"   Recall:    {metrics['recall']}")
    print(f"   F1:        {metrics['f1']}")
    print(f"   Confusion matrix [[TN, FP], [FN, TP]]: {cm}")
    print(f"   Test size: {metrics['test_size']} rows")

    METRICS_PATH.write_text(json.dumps(metrics, indent=2))
    print(f"💾 Saved metrics to {METRICS_PATH}")


if __name__ == "__main__":
    main()
