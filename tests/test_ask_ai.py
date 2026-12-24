
import uuid

import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(monkeypatch):
    class FakeResponse:
        text = "This is a mock AI response."

    class FakeModels:
        def generate_content(self, model, contents):
            return FakeResponse()

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(main, "client", FakeClient())

    return TestClient(main.app)


@pytest.fixture
def auth_headers(client):
    from tests.test_conversations import register_and_login

    unique_email = f"ask_ai_{uuid.uuid4().hex}@example.com"

    return register_and_login(client, unique_email)


def test_ask_ai_requires_authentication(client):
    response = client.post(
        "/ask-ai",
        json={"question": "What is Java?"},
    )

    assert response.status_code == 401


def test_ask_ai_success(client, auth_headers):
    response = client.post(
        "/ask-ai",
        headers=auth_headers,
        json={"question": "What is Java?"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == "What is Java?"
    assert data["answer"] == "This is a mock AI response."


def test_ask_ai_rejects_empty_question(
    client, auth_headers
):
    response = client.post(
        "/ask-ai",
        headers=auth_headers,
        json={"question": ""},
    )

    assert response.status_code == 422


def test_ask_ai_rejects_whitespace_question(
    client, auth_headers
):
    response = client.post(
        "/ask-ai",
        headers=auth_headers,
        json={"question": "     "},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Question cannot be empty."
    )


def test_ask_ai_rejects_missing_question(
    client, auth_headers
):
    response = client.post(
        "/ask-ai",
        headers=auth_headers,
        json={},
    )

    assert response.status_code == 422


def test_ask_ai_rejects_question_over_limit(
    client, auth_headers
):
    response = client.post(
        "/ask-ai",
        headers=auth_headers,
        json={"question": "A" * 5001},
    )

    assert response.status_code == 422


def test_ask_ai_handles_empty_gemini_response(
    client, auth_headers, monkeypatch
):
    class EmptyResponse:
        text = None

    class FakeModels:
        def generate_content(self, model, contents):
            return EmptyResponse()

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(main, "client", FakeClient())

    response = client.post(
        "/ask-ai",
        headers=auth_headers,
        json={"question": "What is Java?"},
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Gemini returned an empty response."
    )


def test_ask_ai_handles_gemini_failure(
    client, auth_headers, monkeypatch
):
    class FakeModels:
        def generate_content(self, model, contents):
            raise RuntimeError("Mock Gemini failure")

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(main, "client", FakeClient())

    response = client.post(
        "/ask-ai",
        headers=auth_headers,
        json={"question": "What is Java?"},
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Unable to process your AI request."
    )


def test_ask_ai_rate_limit(client, auth_headers):
    for _ in range(10):
        response = client.post(
            "/ask-ai",
            headers=auth_headers,
            json={"question": "What is Java?"},
        )

        assert response.status_code == 200

    response = client.post(
        "/ask-ai",
        headers=auth_headers,
        json={"question": "Explain Python."},
    )

    assert response.status_code == 429
