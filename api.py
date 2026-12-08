"""api.py — FastAPI backend for the Phishing Email Detector (v1.1.0)."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from ml_model.hybrid import hybrid_analyze

BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"

app = FastAPI(
    title="Phishing Email Detector API",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Later, restrict this to your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EmailRequest(BaseModel):
    text: str


@app.get("/")
def home():
    # The interface is the home page: opening http://127.0.0.1:8000
    # in a browser shows the web UI, not a JSON message.
    # The JSON status moved to GET /api (and GET /health).
    return _web_file("index.html")


@app.get("/api")
def api_status():
    return {
        "message": "Phishing Email Detector API is running",
        "version": "1.1.0",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


def _web_file(name: str):
    path = WEB_DIR / name
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"Web UI file not found: {name}")
    media_type = {
        ".html": "text/html",
        ".css": "text/css",
        ".js": "application/javascript",
    }.get(path.suffix, "text/plain")
    return FileResponse(path, media_type=media_type)


@app.get("/ui")
def web_ui():
    """Serve the web UI (plain HTML/CSS/JS, no build step)."""
    return _web_file("index.html")


@app.get("/ui/")
def web_ui_slash():
    return _web_file("index.html")


@app.get("/ui/style.css")
def web_ui_css():
    return _web_file("style.css")


@app.get("/ui/app.js")
def web_ui_js():
    return _web_file("app.js")


@app.post("/analyze-hybrid")
def analyze(request: EmailRequest):
    try:
        return hybrid_analyze(request.text)
    except FileNotFoundError as exc:
        # Trained model files are missing — a server problem, not a
        # bad request. Do not crash the import / the whole API.
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:  # noqa: BLE001 - report, don't hide, the cause
        # A plain 500 with no body tells the user nothing. Log the
        # traceback in the terminal and return the reason, so the
        # web UI can show it and the user can paste it for debugging.
        import traceback

        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"{type(exc).__name__}: {exc}")
