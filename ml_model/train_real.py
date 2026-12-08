"""train_real.py — train the ML model on the real dataset.

Run from anywhere: all paths are resolved relative to the repo root.
Dataset file is found case-insensitively (the file on disk is
``Phishing_Email.csv``; the old code looked for the lowercase name
and failed on Linux/macOS).

Dataset: dataset/Phishing_Email.csv — 18,650 rows
(11,322 Safe Email, 7,328 Phishing Email; 18,634 after dropna).
"""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

REPO_ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = REPO_ROOT / "dataset"
MODEL_PATH = REPO_ROOT / "ml_model" / "phishing_model.pkl"
VECTORIZER_PATH = REPO_ROOT / "ml_model" / "vectorizer.pkl"


def find_dataset() -> Path:
    """Find the phishing dataset CSV, matching the name
    case-insensitively so 'Phishing_Email.csv' is found even when
    the code asks for 'phishing_email.csv'."""
    wanted = "phishing_email.csv"
    for candidate in sorted(DATASET_DIR.glob("*.csv")):
        if candidate.name.lower() == wanted:
            return candidate
    csv_files = sorted(DATASET_DIR.glob("*.csv"))
    if csv_files:
        return csv_files[0]
    raise FileNotFoundError(f"No CSV dataset found in {DATASET_DIR}")


def main():
    print("🚀 Loading dataset...")
    dataset_path = find_dataset()
    print(f"📁 Dataset file: {dataset_path}")
    df = pd.read_csv(dataset_path)

    # Keep only useful columns
    df = df[["Email Text", "Email Type"]].dropna()
    df.columns = ["text", "label"]

    print("📊 Raw labels:")
    print(df["label"].value_counts())

    def convert_label(label):
        label = str(label).lower()
        if "safe" in label:
            return 0
        return 1  # phishing/spam

    df["label"] = df["label"].apply(convert_label)
    print("📊 Final label distribution (0 = Safe, 1 = Phishing):")
    print(df["label"].value_counts())

    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["label"],
        test_size=0.2, random_state=42, stratify=df["label"],
    )

    vectorizer = TfidfVectorizer(max_features=5000)
    X_train_vec = vectorizer.fit_transform(X_train)

    model = LogisticRegression(max_iter=300)

    print("🧠 Training ML model...")
    model.fit(X_train_vec, y_train)

    y_pred = model.predict(vectorizer.transform(X_test))
    print("📏 Test-set metrics:")
    print(f"   Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
    print(f"   Precision: {precision_score(y_test, y_pred):.4f}")
    print(f"   Recall:    {recall_score(y_test, y_pred):.4f}")
    print(f"   F1:        {f1_score(y_test, y_pred):.4f}")

    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    print(f"💾 Saved model to {MODEL_PATH}")
    print(f"💾 Saved vectorizer to {VECTORIZER_PATH}")
    print("✅ MODEL TRAINED SUCCESSFULLY ON REAL DATASET")


if __name__ == "__main__":
    main()
