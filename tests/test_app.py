"""
Tests for the StadiumGPT AI Flask backend.

Covers every route (/, /crowd, /chat, /dashboard, /navigation), the
rule-based multilingual fallback responder, in-memory data caching,
rate limiting and security headers.
"""

import pytest

import app as app_module
from app import app, generate_fallback_reply, is_rate_limited, load_stadium_data


@pytest.fixture()
def client():
    """A Flask test client, with a clean rate-limit log for every test."""
    app_module._request_log.clear()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


@pytest.fixture()
def stadium_data():
    return load_stadium_data()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

def test_index_serves_html(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"StadiumGPT" in response.data


def test_crowd_returns_gates_and_summary(client, stadium_data):
    response = client.get("/crowd")
    assert response.status_code == 200
    body = response.get_json()
    assert len(body["gates"]) == len(stadium_data["gates"])
    assert "overall_level" in body["summary"]


def test_dashboard_returns_all_sections(client):
    response = client.get("/dashboard")
    assert response.status_code == 200
    body = response.get_json()
    for key in ("admin", "transportation", "sustainability", "crowd_summary"):
        assert key in body


def test_navigation_returns_gates_and_facilities(client, stadium_data):
    response = client.get("/navigation")
    assert response.status_code == 200
    body = response.get_json()
    assert len(body["gates"]) == len(stadium_data["gates"])
    assert len(body["facilities"]) == len(stadium_data["facilities"])


def test_chat_rejects_empty_message(client):
    response = client.post("/chat", json={"message": ""})
    assert response.status_code == 400


def test_chat_answers_gate_query(client):
    response = client.post("/chat", json={"message": "Where is Gate B?"})
    assert response.status_code == 200
    assert "Gate B" in response.get_json()["reply"]


def test_chat_defaults_to_english_when_language_omitted(client):
    response = client.post("/chat", json={"message": "Find nearest restroom"})
    assert response.status_code == 200
    assert "restroom" in response.get_json()["reply"].lower()


def test_chat_translates_reply_for_selected_language(client):
    response = client.post(
        "/chat", json={"message": "Find nearest restroom", "language": "Spanish"}
    )
    assert response.status_code == 200
    assert "Baño" in response.get_json()["reply"]


# ---------------------------------------------------------------------------
# Security: headers and rate limiting
# ---------------------------------------------------------------------------

def test_security_headers_present(client):
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "Content-Security-Policy" in response.headers


def test_chat_is_rate_limited_after_too_many_requests(client):
    for _ in range(app_module.RATE_LIMIT_MAX):
        response = client.post("/chat", json={"message": "Where is Gate B?"})
        assert response.status_code == 200

    limited_response = client.post("/chat", json={"message": "Where is Gate B?"})
    assert limited_response.status_code == 429


def test_is_rate_limited_allows_distinct_clients_independent_budgets():
    app_module._request_log.clear()
    for _ in range(app_module.RATE_LIMIT_MAX):
        assert is_rate_limited("client-a") is False
    assert is_rate_limited("client-a") is True
    assert is_rate_limited("client-b") is False


# ---------------------------------------------------------------------------
# In-memory data caching
# ---------------------------------------------------------------------------

def test_stadium_data_is_cached_after_first_load():
    first = load_stadium_data()
    second = load_stadium_data()
    assert first is second


# ---------------------------------------------------------------------------
# Offline multilingual fallback responder
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "message,expected_substring",
    [
        ("Emergency exit?", "Emergency Exit"),
        ("Which gate has less crowd?", "Gate C"),
        ("How full is parking?", "Parking"[:0] or "%"),
        ("Is the metro running?", "Metro"),
        ("Is the bus running?", "Bus"),
        ("Guide me to my seat", "ticket"),
        ("asdkjaslkdj nonsense query", "help"),
    ],
)
def test_fallback_reply_covers_every_intent(stadium_data, message, expected_substring):
    reply = generate_fallback_reply(message, stadium_data, "English")
    assert expected_substring.lower() in reply.lower()


@pytest.mark.parametrize("language", ["English", "Spanish", "French", "Arabic", "Hindi"])
def test_fallback_reply_works_in_every_supported_language(stadium_data, language):
    reply = generate_fallback_reply("Where is Gate B?", stadium_data, language)
    assert "12" in reply  # Gate B's wait time, unaffected by translation
    assert len(reply) > 0


def test_translate_hint_mentions_gemini_api_key(stadium_data):
    reply = generate_fallback_reply("Translate Welcome into Spanish", stadium_data, "English")
    assert "GEMINI_API_KEY" in reply
