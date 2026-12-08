# AI-Powered Phishing Email Detector

An intelligent phishing email detection platform developed using Python and Machine Learning. The project combines rule-based analysis with a machine learning classifier to detect phishing emails and expose the detection engine through a FastAPI REST API. A Chrome extension is included for quick email analysis.

---

# Overview

Phishing emails remain one of the most common cyberattacks targeting individuals and organizations. This project aims to improve phishing detection by combining traditional security rules with machine learning techniques.

The platform analyzes email content, calculates a phishing score, predicts whether an email is legitimate or phishing, and produces a final hybrid verdict.

---

# Features

## Rule-Based Detection

- Suspicious keyword detection
- Phishing score calculation
- URL pattern detection
- Email classification
  - Safe
  - Suspicious
  - Highly Suspicious

### Suspicious Keywords

- urgent
- verify account
- click here
- password
- bank
- login immediately

---

## Machine Learning Detection

The machine learning engine includes:

- TF-IDF Vectorization
- Logistic Regression Classifier
- Confidence Score Prediction
- Real phishing email dataset for training

---

## Hybrid Detection Engine

The final result combines:

- Rule-based analysis
- Machine learning prediction
- Basic email header analysis

This approach improves detection reliability compared to using either technique independently.

---

# Technology Stack

## Backend

- Python
- FastAPI
- Pydantic
- Uvicorn

## Machine Learning

- Scikit-learn
- TF-IDF Vectorizer
- Logistic Regression
- Joblib

## Browser Extension

- HTML
- CSS
- JavaScript
- Chrome Extension API

## Development Tools

- Git
- GitHub
- Visual Studio Code

---

# Project Architecture

```
                    User
                      │
                      ▼
            Chrome Extension
                      │
                      ▼
              FastAPI REST API
                      │
          ┌───────────┴───────────┐
          │                       │
          ▼                       ▼
 Rule-Based Engine         Machine Learning
          │                       │
          └───────────┬───────────┘
                      ▼
             Hybrid Detection
                      │
                      ▼
              Detection Result
```

---

# Project Structure

```
Phishing-Email-Detector/
│
├── api.py
├── Procfile
├── README.md
├── requirements.txt
├── setup.py
│
├── web/                      # Web UI served at GET / (home page, also /ui)
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── phishing_detector/
│   ├── detector.py
│   ├── cli.py
│   └── __init__.py
│
├── ml_model/
│   ├── train.py
│   ├── train_real.py
│   ├── evaluate.py
│   ├── metrics.json
│   ├── predict.py
│   ├── hybrid.py
│   ├── header_analyzer.py
│   ├── email_parser.py
│   ├── phishing_model.pkl
│   └── vectorizer.pkl
│
├── chrome_extension/
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.js
│   ├── style.css
│   ├── background.js
│   └── content.js
│
├── dataset/
│   └── Phishing_Email.csv
│
└── tests/
    ├── test_detector.py
    ├── test_hybrid.py
    └── test_header_analyzer.py
```

---

# Installation

Clone the repository

```bash
git clone https://github.com/adityawakde/Phishing-Email-Detector.git
```

Navigate to the project

```bash
cd Phishing-Email-Detector
```

Create a virtual environment

```bash
python3 -m venv venv
```

Activate the virtual environment

### macOS / Linux

```bash
source venv/bin/activate
```

### Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

> **Use Python 3.11.** `runtime.txt` pins `python-3.11.9`. The pinned
> versions in `requirements.txt` (numpy 2.0.2, scikit-learn 1.6.1) have
> no ready-made wheel for Python 3.15, so `pip install -r
> requirements.txt` on Python 3.15 tries to build numpy from C source
> and fails with `metadata-generation-failed` / `std::ptrdiff_t` errors.
> On a Mac with Homebrew, use Python 3.11 instead:
>
> ```bash
> brew install python@3.11
> /opt/homebrew/opt/python@3.11/bin/python3.11 -m venv venv
> source venv/bin/activate
> pip install -r requirements.txt
> python -c "import sklearn; print(sklearn.__version__)"  # should print 1.6.1
> ```

---

# Troubleshooting

- `ModuleNotFoundError: No module named 'sklearn'` on
  `POST /analyze-hybrid` (HTTP 500): scikit-learn is not installed in
  the active virtual environment. Activate the venv and run
  `pip install -r requirements.txt` (with Python 3.11, see above).
  FastAPI and joblib alone are not enough — the `.pkl` model can only
  be loaded by scikit-learn.
- `pip install` fails building numpy on Python 3.15: see the Python
  3.11 note above — do not retry the same install on Python 3.15.

---

# Running the API

Start the FastAPI server

```bash
uvicorn api:app --reload
```

Open the Swagger documentation

```
http://127.0.0.1:8000/docs
```

---

# Web UI

No build step, no framework — plain HTML/CSS/JS served by the same API.

```bash
uvicorn api:app --reload
```

Then open the interface directly at the home page:

```
http://127.0.0.1:8000
```

(`/ui` opens the same page. The JSON API status is now at `http://127.0.0.1:8000/api`.)

Paste an email, click **Analyze email**, or use **Try a phishing example** / **Try a safe example**. The result shows a coloured verdict badge (green Safe, amber Suspicious, red Highly Suspicious), a score meter, and separate sections for the ML prediction, the rule-based check, the SPF/DKIM/DMARC header checks and the reasons behind the verdict.

> Screenshot: not included in this repo yet — take one from `http://127.0.0.1:8000` and add it here.

---

# API

## Analyze Email

**Endpoint**

```
POST /analyze-hybrid
```

### Request

```json
{
    "text": "URGENT! Verify your bank account immediately."
}
```

### Example Response

```json
{
    "final_verdict": "HIGHLY SUSPICIOUS",
    "hybrid_score": 11.83,
    "headers": {
        "spf_check": "none",
        "dkim_check": "none",
        "dmarc_check": "none",
        "domain_spoof": false,
        "suspicious_sender": false,
        "reasons": ["No SPF, DKIM or DMARC results in the headers — the sender could not be authenticated."]
    },
    "ml": {
        "label": "Phishing",
        "confidence": 98.3,
        "phishing_probability": 0.983
    },
    "rules": {
        "score": 7,
        "classification": "Highly Suspicious"
    },
    "reasons": [
        "No SPF, DKIM or DMARC results in the headers — the sender could not be authenticated.",
        "Suspicious phrases found: bank, click here, urgent.",
        "ML model says Phishing (98.3% confidence)."
    ]
}
```

Verdict levels: `SAFE` (score < 2), `SUSPICIOUS` (2 to < 8), `HIGHLY SUSPICIOUS` (>= 8).

Other endpoints: `GET /` (API info), `GET /health` (`{"status": "ok"}`), `GET /ui` (web UI).

---

# Evaluation

Measured with `ml_model/evaluate.py` on the committed model — no retraining. Dataset: `dataset/Phishing_Email.csv`, 18,650 rows (11,322 Safe, 7,328 Phishing; 18,634 after dropna). Stratified 80/20 split, `random_state=42`, test size 3,727 rows. Model: TF-IDF (`max_features=5000`) + Logistic Regression (`max_iter=300`). Full results in `ml_model/metrics.json`.

| Metric | Value |
|--------|-------|
| Accuracy | 0.9718 |
| Precision | 0.9502 |
| Recall | 0.9795 |
| F1 | 0.9646 |

Confusion matrix `[[TN, FP], [FN, TP]]`: `[[2190, 75], [30, 1432]]`

Reproduce it:

```bash
python ml_model/evaluate.py
```

---

# Chrome Extension

The Chrome extension currently supports:

- Manual email text input
- Right-click any selected text → **Check with Phishing Detector**
- Reading the open email body on Gmail / Outlook (content script)
- Communication with the FastAPI backend
- Instant phishing analysis with the full hybrid result: verdict badge, score meter, ML, rules, SPF/DKIM/DMARC header checks and reasons

Load it in Chrome: `chrome://extensions` → Developer mode → Load unpacked → select the `chrome_extension/` folder. The API must be running at `http://127.0.0.1:8000`.

---

# Current Project Status

| Module | Status |
|----------|--------|
| Rule-Based Detection | ✅ Completed |
| Machine Learning Model | ✅ Completed |
| Hybrid Detection Engine | ✅ Completed |
| FastAPI REST API | ✅ Completed |
| API Documentation (Swagger) | ✅ Completed |
| Chrome Extension | ✅ Completed |
| Web UI (`/`, also `/ui`) | ✅ Completed |
| Real header analysis (SPF/DKIM/DMARC) | ✅ Completed |
| Evaluation metrics | ✅ Completed |
| Cloud Deployment | 🔄 In Progress |
| React Dashboard | ⏳ Planned |
| Database Integration | ⏳ Planned |
| Gmail Scanner | ⏳ Planned |
| Enterprise Email Security Features | ⏳ Planned |

---

# Roadmap

## Version 1.0

- Rule-based phishing detection
- Machine learning model
- Hybrid detection engine
- FastAPI REST API
- Chrome extension

## Version 1.1 — released in this update

- Fixed `train_real.py` dataset filename bug (`phishing_email.csv` → the real `Phishing_Email.csv`, found case-insensitively, paths relative to the repo root) and added stratified split + test metrics
- Replaced the simulated header check with real header analysis: Authentication-Results / Received-SPF, DKIM-Signature, DMARC, From vs Reply-To vs Return-Path domain mismatch and display-name spoofing; missing results now report `"none"`, never `"pass"`
- Hybrid verdict is now 3 levels — SAFE / SUSPICIOUS / HIGHLY SUSPICIOUS — and the scoring bug is fixed: ML now contributes `(phishing_probability − 0.5) × 10`, so a Safe prediction lowers the risk instead of adding to it
- Model/vectorizer loading is now lazy and relative to the file location, so the API and scripts work from any directory; `predict.py` now also returns `phishing_probability`
- Chrome extension completed: real `background.js` (service worker, right-click menu, API base in storage) and `content.js` (selected text / Gmail / Outlook body), Manifest V3 v1.1.0, redesigned popup with verdict badge, score meter, ML, rules, header chips and reasons
- New web UI at `GET /ui` (plain HTML/CSS/JS, same clean design as the popup, with phishing / safe example buttons)
- New `ml_model/evaluate.py` + `ml_model/metrics.json`: Accuracy 0.9718, Precision 0.9502, Recall 0.9795, F1 0.9646 on the 3,727-row held-out test split
- New tests: `tests/test_hybrid.py` and `tests/test_header_analyzer.py` (31 tests pass in total)
- API: `GET /health`, version bumped to 1.1.0, missing-model errors return 503 instead of crashing on import
- Fixed the README clone URL (`PhishingEmailDetector.git` → `Phishing-Email-Detector.git`)

## Version 1.2 (planned)

- Deploy API on Render
- Public REST API
- Production configuration

## Version 1.2

- Database integration
- Scan history
- React dashboard

## Version 1.3

- Gmail integration
- Automatic email scanning
- Improved browser extension

## Version 2.0

- URL reputation analysis
- Docker support
- CI/CD pipeline

(SPF / DKIM / DMARC header analysis was completed in v1.1.0, not v2.0.)

---

# Future Improvements

- Multiple machine learning models
- Deep learning-based phishing detection
- Attachment scanning
- Domain reputation analysis
- Threat intelligence integration
- Real-time monitoring dashboard

---

# Author

Aditya Wakde

---

# License

This project is intended for educational purposes and cybersecurity research. It should only be used in authorized environments and for ethical security testing.