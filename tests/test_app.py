import pytest
import requests
from fastapi.testclient import TestClient

import app as homework_app


@pytest.fixture
def client():
    return TestClient(homework_app.app)


def test_homepage_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Homework Helper" in response.text
    assert 'id="question-form"' in response.text
    assert 'id="service-status"' in response.text
    assert 'id="study-mode"' in response.text
    assert 'value="flashcards"' in response.text
    assert 'id="safety-gate"' in response.text
    assert 'id="safety-agree-button"' in response.text


def test_health_reports_missing_api_key(client, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "running", "gemini_configured": False}


def test_health_reports_configured_api_key(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    response = client.get("/api/health")
    assert response.json()["gemini_configured"] is True


def test_question_validation_rejects_empty_and_oversized_input(client):
    assert client.post("/api/ask", json={"question": ""}).status_code == 422
    assert client.post("/api/ask", json={"question": "x" * 12001}).status_code == 422


def test_whitespace_question_is_rejected(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    response = client.post("/api/ask", json={"question": "   "})
    assert response.status_code == 400


def test_missing_api_key_returns_helpful_error(client, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    response = client.post("/api/ask", json={"question": "What is 2 + 2?"})
    assert response.status_code == 503
    assert "API key" in response.json()["detail"]


def test_invalid_model_name_is_rejected(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "bad model name")
    response = client.post("/api/ask", json={"question": "Explain fractions"})
    assert response.status_code == 500


def test_successful_gemini_answer(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    captured = {}

    class FakeResponse:
        status_code = 200

        @staticmethod
        def json():
            return {
                "candidates": [{
                    "content": {
                        "parts": [{"text": " First step. "}, {"text": "Then solve."}]
                    }
                }]
            }

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return FakeResponse()

    monkeypatch.setattr(homework_app.requests, "post", fake_post)
    response = client.post("/api/ask", json={"question": "  Explain 2 + 2  "})

    assert response.status_code == 200
    assert response.json() == {"answer": "First step.\nThen solve."}
    assert captured["json"]["contents"][0]["parts"][0]["text"] == "Explain 2 + 2"
    assert captured["headers"] == {"x-goog-api-key": "test-key"}


@pytest.mark.parametrize(
    ("status_code", "message"),
    [
        (401, "rejected its API key"),
        (403, "rejected its API key"),
        (429, "usage limit"),
        (500, "could not answer"),
    ],
)
def test_gemini_http_errors_are_sanitized(client, monkeypatch, status_code, message):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    monkeypatch.setattr(
        homework_app.requests,
        "post",
        lambda *args, **kwargs: type("Response", (), {"status_code": status_code})(),
    )
    response = client.post("/api/ask", json={"question": "Explain gravity"})
    assert response.status_code == 502
    assert message in response.json()["detail"]


def test_gemini_timeout_returns_gateway_timeout(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    def timeout(*args, **kwargs):
        raise requests.Timeout("private upstream detail")

    monkeypatch.setattr(homework_app.requests, "post", timeout)
    response = client.post("/api/ask", json={"question": "Explain gravity"})
    assert response.status_code == 504
    assert "too long" in response.json()["detail"]
    assert "private upstream detail" not in response.text


def test_gemini_connection_error_returns_gateway_error(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    def fail(*args, **kwargs):
        raise requests.ConnectionError("private network detail")

    monkeypatch.setattr(homework_app.requests, "post", fail)
    response = client.post("/api/ask", json={"question": "Explain gravity"})
    assert response.status_code == 502
    assert "Could not connect" in response.json()["detail"]
    assert "private network detail" not in response.text


def test_unreadable_gemini_json_returns_gateway_error(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    class FakeResponse:
        status_code = 200

        @staticmethod
        def json():
            raise ValueError("not JSON")

    monkeypatch.setattr(homework_app.requests, "post", lambda *args, **kwargs: FakeResponse())
    response = client.post("/api/ask", json={"question": "Explain gravity"})
    assert response.status_code == 502
    assert "unreadable response" in response.json()["detail"]


@pytest.mark.parametrize("bad_payload", [[], None, {}, {"candidates": [None]}, {"candidates": [{"content": {"parts": "wrong"}}]}])
def test_unexpected_or_empty_gemini_payload_is_handled(client, monkeypatch, bad_payload):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    class FakeResponse:
        status_code = 200

        @staticmethod
        def json():
            return bad_payload

    monkeypatch.setattr(homework_app.requests, "post", lambda *args, **kwargs: FakeResponse())
    response = client.post("/api/ask", json={"question": "Explain gravity"})
    assert response.status_code == 502
    assert response.json()["detail"]


def test_static_assets_are_available(client):
    response = client.get("/static/style.css")
    assert response.status_code == 200
    assert "box-sizing" in response.text
    script = client.get("/static/app.js")
    assert script.status_code == 200
    assert "mode: studyModeInput.value" in script.text


def test_release_endpoints_and_security_headers(client):
    homepage = client.get("/")
    assert homepage.status_code == 200
    assert 'rel="manifest"' in homepage.text
    assert homepage.headers["x-content-type-options"] == "nosniff"
    assert homepage.headers["x-frame-options"] == "DENY"

    manifest = client.get("/static/manifest.webmanifest")
    assert manifest.status_code == 200
    assert manifest.json()["name"] == "Homework Helper"

    worker = client.get("/sw.js")
    assert worker.status_code == 200
    assert worker.headers["service-worker-allowed"] == "/"

    privacy = client.get("/privacy")
    assert privacy.status_code == 200
    assert "Privacy Policy" in privacy.text


def test_native_app_origin_can_call_api(client):
    response = client.options(
        "/api/ask",
        headers={
            "Origin": "capacitor://localhost",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "capacitor://localhost"
    assert "POST" in response.headers["access-control-allow-methods"]


def test_unapproved_origin_is_not_granted_cors_access(client):
    response = client.options(
        "/api/ask",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_api_responses_are_not_cached(client):
    health = client.get("/api/health")
    assert health.headers["cache-control"] == "no-store"


@pytest.mark.parametrize(
    ("mode", "expected_instruction"),
    [
        ("explain", "Explain the idea step by step"),
        ("hints", "Give one useful hint at a time"),
        ("quiz", "Create a short practice quiz"),
        ("flashcards", "Create 5 concise study flashcards"),
    ],
)
def test_study_modes_select_the_correct_tutor_instruction(client, monkeypatch, mode, expected_instruction):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    captured = {}

    class FakeResponse:
        status_code = 200

        @staticmethod
        def json():
            return {"candidates": [{"content": {"parts": [{"text": "Ready to learn!"}]}}]}

    def fake_post(url, **kwargs):
        captured.update(kwargs)
        return FakeResponse()

    monkeypatch.setattr(homework_app.requests, "post", fake_post)
    response = client.post("/api/ask", json={"question": "Fractions", "mode": mode})
    assert response.status_code == 200
    system_text = captured["json"]["systemInstruction"]["parts"][0]["text"]
    assert expected_instruction in system_text
    assert "private personal information" in system_text


def test_unknown_study_mode_is_rejected(client):
    response = client.post("/api/ask", json={"question": "Fractions", "mode": "do-anything"})
    assert response.status_code == 422


def test_safety_policy_and_user_guide_are_served(client):
    safety = client.get("/safety")
    assert safety.status_code == 200
    assert "Safety &amp; Acceptable Use Policy" in safety.text
    assert "emergency service" in safety.text

    guide = client.get("/guide")
    assert guide.status_code == 200
    assert "How to use Homework Helper" in guide.text
    assert "Make flashcards" in guide.text


def test_privacy_policy_explains_unknown_provider_retention(client):
    response = client.get("/privacy")
    assert response.status_code == 200
    assert "does not mean that no data is retained anywhere" in response.text
    assert "not age verification" in response.text


def test_security_policy_is_present_in_repository():
    from pathlib import Path

    security_policy = Path(homework_app.__file__).resolve().parent / "SECURITY.md"
    assert security_policy.is_file()
    assert "Report a vulnerability" in security_policy.read_text(encoding="utf-8")


def test_ocr_is_loaded_on_demand_and_images_are_resized(client):
    script = client.get("/static/app.js")
    assert script.status_code == 200
    assert "function loadOcrLibrary()" in script.text
    assert "createWorker" in script.text
    assert "maxDimension = 1600" in script.text


def test_responsive_mobile_and_reduced_motion_styles(client):
    styles = client.get("/static/style.css")
    assert styles.status_code == 200
    assert "@media (max-width: 700px)" in styles.text
    assert "env(safe-area-inset-bottom)" in styles.text
    assert "prefers-reduced-motion: reduce" in styles.text
