"""
StadiumGPT AI - Flask backend
Serves the single-page frontend and exposes JSON APIs for crowd data,
the AI chat assistant (Google Gemini) and the admin dashboard.
"""

import json
import os
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional

from flask import Flask, Response, jsonify, render_template, request
from flask.typing import ResponseReturnValue

from translations import (
    CROWD_TRANSLATIONS,
    FACILITY_NAME_TRANSLATIONS,
    JOIN_WORD,
    LANGUAGE_CODE,
    LOCATION_TRANSLATIONS,
    REPLY_TEMPLATES,
    STATUS_TRANSLATIONS,
    WELCOME_TRANSLATIONS,
    translate_value,
)

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

# ---------------------------------------------------------------------------
# App configuration
# ---------------------------------------------------------------------------

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "stadium_data.json"

# Set your Gemini API key as an environment variable before running:
#   Windows (PowerShell):  $env:GEMINI_API_KEY="your-key-here"
#   macOS/Linux:            export GEMINI_API_KEY="your-key-here"
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL_NAME = "gemini-1.5-flash"

if GEMINI_AVAILABLE and GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


@app.after_request
def set_security_headers(response: Response) -> Response:
    """Attach baseline security headers to every response."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    # microphone stays enabled for the chat's voice-input (Web Speech API);
    # everything else this app doesn't use is explicitly denied.
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=(self)"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; connect-src 'self'"
    )
    return response


# ---------------------------------------------------------------------------
# Minimal in-memory rate limiting for /chat (no external dependency needed).
# Caps each client IP to RATE_LIMIT_MAX requests per RATE_LIMIT_WINDOW_SECONDS.
# ---------------------------------------------------------------------------

RATE_LIMIT_MAX = 20
RATE_LIMIT_WINDOW_SECONDS = 60
_request_log: Dict[str, List[float]] = defaultdict(list)


def is_rate_limited(client_id: str) -> bool:
    """Return True and record the hit if client_id has exceeded the request budget."""
    now = time.time()
    window_start = now - RATE_LIMIT_WINDOW_SECONDS
    recent = [t for t in _request_log[client_id] if t > window_start]
    recent.append(now)
    _request_log[client_id] = recent
    return len(recent) > RATE_LIMIT_MAX


_stadium_data_cache: Optional[Dict[str, Any]] = None


def load_stadium_data() -> Dict[str, Any]:
    """Return the stadium dataset, reading stadium_data.json once and caching it in memory.

    The dataset is static demo data for this app (nothing mutates it after
    load - see the read-only usage throughout this module), so re-reading it
    from disk on every request is unnecessary I/O.
    """
    global _stadium_data_cache
    if _stadium_data_cache is None:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            _stadium_data_cache = json.load(f)
    return _stadium_data_cache


def build_system_context(data: Dict[str, Any], language: str) -> str:
    """Build a compact context string describing the stadium for the AI prompt."""
    gates = ", ".join(
        f"{g['name']} ({g['location']}): crowd {g['crowd_level']}, "
        f"wait {g['wait_time_minutes']} min"
        for g in data["gates"]
    )
    facilities = ", ".join(
        f"{f['name']}: {f['status']}" for f in data["facilities"]
    )
    transport = data["transportation"]

    context = (
        "You are StadiumGPT AI, a smart assistant for FIFA World Cup 2026 fans "
        "at the stadium. Answer briefly (2-4 sentences max), be friendly and "
        "useful. Use the live stadium data below to answer questions about "
        "gates, crowd levels, restrooms, medical, emergency exits, parking, "
        "transportation, seating and translations.\n\n"
        f"GATES: {gates}\n"
        f"FACILITIES: {facilities}\n"
        f"PARKING: {transport['parking']['capacity_percent_full']}% full, "
        f"{transport['parking']['available_spots']} spots available.\n"
        f"METRO: {transport['metro']['status']}, next arrival "
        f"{transport['metro']['next_arrival_minutes']} min.\n"
        f"BUS: {transport['bus']['status']}, next arrival "
        f"{transport['bus']['next_arrival_minutes']} min.\n"
        "If asked to translate text, translate it directly and concisely.\n"
        "If asked about an emergency, prioritize safety and point to the "
        "nearest emergency exit.\n"
        f"Always respond in {language}, regardless of what language the "
        "question was asked in.\n"
    )
    return context


def generate_fallback_reply(message: str, data: Dict[str, Any], language: str = "English") -> str:
    """Rule-based fallback answer used when no Gemini API key is configured.

    Translates its canned replies into the requested language using the
    offline phrase tables in translations.py, so the multilingual assistant
    demo works without any external API calls.
    """
    text = message.lower()
    lang = LANGUAGE_CODE.get(language, "en")
    t = REPLY_TEMPLATES.get(lang, REPLY_TEMPLATES["en"])

    def loc(value: str, table: Dict[str, Dict[str, str]]) -> str:
        return translate_value(value, lang, table)

    for gate in data["gates"]:
        if gate["name"].lower() in text:
            return t["gate_info"].format(
                gate=gate["name"],
                location=loc(gate["location"], LOCATION_TRANSLATIONS),
                crowd=loc(gate["crowd_level"], CROWD_TRANSLATIONS),
                wait=gate["wait_time_minutes"],
            )

    if "restroom" in text or "bathroom" in text or "toilet" in text:
        restrooms = [f for f in data["facilities"] if f["type"] == "Restroom"]
        nearest = min(restrooms, key=lambda r: 0 if r["status"] == "Available" else 1)
        return t["restroom"].format(
            name=loc(nearest["name"], FACILITY_NAME_TRANSLATIONS),
            status=loc(nearest["status"], STATUS_TRANSLATIONS),
        )

    if "emergency" in text or "exit" in text:
        exits = [f for f in data["facilities"] if f["type"] == "Emergency Exit"]
        join_word = JOIN_WORD.get(lang, "and")
        names = f" {join_word} ".join(loc(e["name"], FACILITY_NAME_TRANSLATIONS) for e in exits)
        return t["emergency"].format(names=names)

    if "medical" in text or "doctor" in text or "first aid" in text:
        medical = next(f for f in data["facilities"] if f["type"] == "Medical")
        return t["medical"].format(
            name=loc(medical["name"], FACILITY_NAME_TRANSLATIONS),
            status=loc(medical["status"], STATUS_TRANSLATIONS),
        )

    if "parking" in text:
        p = data["transportation"]["parking"]
        return t["parking"].format(percent=p["capacity_percent_full"], spots=p["available_spots"])

    if "metro" in text or "train" in text:
        m = data["transportation"]["metro"]
        return t["metro"].format(status=loc(m["status"], STATUS_TRANSLATIONS), mins=m["next_arrival_minutes"])

    if "bus" in text:
        b = data["transportation"]["bus"]
        return t["bus"].format(status=loc(b["status"], STATUS_TRANSLATIONS), mins=b["next_arrival_minutes"])

    if "crowd" in text and ("less" in text or "least" in text or "low" in text):
        quietest = min(data["gates"], key=lambda g: g["wait_time_minutes"])
        return t["quietest"].format(gate=quietest["name"], wait=quietest["wait_time_minutes"])

    if "translate" in text:
        return t["translate_hint"].format(welcome=WELCOME_TRANSLATIONS.get(lang, "Welcome"))

    if "seat" in text:
        return t["seat"]

    return t["default"]


def call_gemini(message: str, data: Dict[str, Any], language: str = "English") -> str:
    """Call the Gemini API with stadium context and return the reply text."""
    context = build_system_context(data, language)
    model = genai.GenerativeModel(
        model_name=GEMINI_MODEL_NAME,
        system_instruction=context,
    )
    response = model.generate_content(message)
    return response.text.strip()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index() -> str:
    """Serve the single-page frontend."""
    return render_template("index.html")


@app.route("/crowd")
def crowd() -> ResponseReturnValue:
    """Return current crowd levels for all gates plus the overall summary."""
    data = load_stadium_data()
    return jsonify({
        "gates": data["gates"],
        "summary": data["crowd_summary"],
    })


@app.route("/chat", methods=["POST"])
def chat() -> ResponseReturnValue:
    """Receive a user chat message and return the AI assistant's reply."""
    if is_rate_limited(request.remote_addr):
        return jsonify({"reply": "Too many requests - please wait a moment and try again."}), 429

    payload = request.get_json(silent=True) or {}
    message = (payload.get("message") or "").strip()
    language = (payload.get("language") or "English").strip()

    if not message:
        return jsonify({"reply": "Please type a question so I can help."}), 400

    data = load_stadium_data()

    if GEMINI_AVAILABLE and GEMINI_API_KEY:
        try:
            reply = call_gemini(message, data, language)
        except Exception as exc:  # noqa: BLE001 - surface a friendly fallback
            reply = generate_fallback_reply(message, data, language)
            app.logger.warning("Gemini call failed, using fallback: %s", exc)
    else:
        reply = generate_fallback_reply(message, data, language)

    return jsonify({"reply": reply})


@app.route("/dashboard")
def dashboard() -> ResponseReturnValue:
    """Return the full admin dashboard snapshot."""
    data = load_stadium_data()
    return jsonify({
        "admin": data["admin_dashboard"],
        "transportation": data["transportation"],
        "sustainability": data["sustainability"],
        "crowd_summary": data["crowd_summary"],
    })


@app.route("/navigation")
def navigation() -> ResponseReturnValue:
    """Return gates and facilities used to render the navigation map."""
    data = load_stadium_data()
    return jsonify({
        "gates": data["gates"],
        "facilities": data["facilities"],
    })


if __name__ == "__main__":
    # Default port is 5000. On macOS, AirPlay Receiver also listens on 5000
    # and can intercept requests - set PORT to something else (e.g. 5001) if
    # the chat or dashboards fail to load data after the page itself loads.
    port = int(os.environ.get("PORT", 5000))
    # Debug mode is OFF by default - it exposes an interactive, code-executing
    # debugger on any unhandled exception and must never run in production.
    # Opt in locally for auto-reload while developing: FLASK_DEBUG=true python app.py
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(debug=debug_mode, host="0.0.0.0", port=port)
