
import uuid

import pytest
import pymupdf
from fastapi.testclient import TestClient

import main


def register_and_login(client, email):
    password = "StrongPass123"

    register_response = client.post(
        "/auth/register",
        json={"email": email, "password": password},
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_test_pdf(text="Resume: Java, Python, SQL"):
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


@pytest.fixture
def client():
    return TestClient(main.app)


@pytest.fixture
def auth_headers(client):
    email = f"resume_rag_{uuid.uuid4().hex}@example.com"
    return register_and_login(client, email)


# ---------------- UPLOAD RESUME TESTS ----------------

def test_upload_resume_requires_authentication(client):
    response = client.post(
        "/upload-resume",
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf",
            )
        },
    )
    assert response.status_code == 401


def test_upload_resume_rejects_non_pdf(client, auth_headers):
    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={"file": ("resume.txt", b"Hello", "text/plain")},
    )
    assert response.status_code == 400


def test_upload_resume_rejects_empty_file(client, auth_headers):
    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={"file": ("resume.pdf", b"", "application/pdf")},
    )
    assert response.status_code == 400


def test_upload_resume_rejects_invalid_pdf(client, auth_headers):
    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                b"not a valid pdf",
                "application/pdf",
            )
        },
    )
    assert response.status_code == 400


def test_upload_resume_success(client, auth_headers):
    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "resume.pdf"
    assert "extracted_text" in data
    assert "Resume: Java, Python, SQL" in data["extracted_text"]


def test_upload_resume_rejects_oversized_pdf(
    client, auth_headers, monkeypatch
):
    monkeypatch.setattr(main, "MAX_UPLOAD_SIZE", 100)

    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={
            "file": (
                "large_resume.pdf",
                b"A" * 101,
                "application/pdf",
            )
        },
    )
    assert response.status_code == 413


# ---------------- INDEX RESUME TESTS ----------------

def test_index_resume_requires_authentication(client):
    response = client.post(
        "/index-resume",
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf",
            )
        },
    )
    assert response.status_code == 401


def test_index_resume_rejects_non_pdf(client, auth_headers):
    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={"file": ("resume.txt", b"Hello", "text/plain")},
    )
    assert response.status_code == 400


def test_index_resume_rejects_empty_file(client, auth_headers):
    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={"file": ("resume.pdf", b"", "application/pdf")},
    )
    assert response.status_code == 400


def test_index_resume_rejects_invalid_pdf(client, auth_headers):
    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                b"not a valid pdf",
                "application/pdf",
            )
        },
    )
    assert response.status_code == 400


def test_index_resume_success(client, auth_headers, monkeypatch):
    captured = {}

    def fake_add_documents(chunks, document_id, user_id):
        captured["chunks"] = chunks
        captured["document_id"] = document_id
        captured["user_id"] = user_id
        return len(chunks)

    monkeypatch.setattr(main, "add_documents", fake_add_documents)

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chunks_indexed"] == len(captured["chunks"])
    assert data["document_id"] == captured["document_id"]
    assert data["user_id"] == captured["user_id"]
    assert captured["chunks"]


def test_index_resume_rejects_no_readable_text(
    client, auth_headers, monkeypatch
):
    monkeypatch.setattr(main, "split_text", lambda text: [])

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf",
            )
        },
    )
    assert response.status_code == 400


def test_index_resume_rejects_empty_chunks(
    client, auth_headers, monkeypatch
):
    monkeypatch.setattr(
        main,
        "split_text",
        lambda text: ["", "   "],
    )

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf",
            )
        },
    )
    assert response.status_code == 400


def test_index_resume_handles_service_failure(
    client, auth_headers, monkeypatch
):
    def raise_error(*args, **kwargs):
        raise RuntimeError("Vector database error")

    monkeypatch.setattr(main, "add_documents", raise_error)

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf",
            )
        },
    )
    assert response.status_code == 500


def test_index_resume_rejects_oversized_pdf(
    client, auth_headers, monkeypatch
):
    monkeypatch.setattr(main, "MAX_UPLOAD_SIZE", 100)

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "large_resume.pdf",
                b"A" * 101,
                "application/pdf",
            )
        },
    )
    assert response.status_code == 413


# ---------------- ASK RESUME TESTS ----------------

def test_ask_resume_requires_authentication(client):
    response = client.post(
        "/ask-resume",
        json={
            "question": "What skills do I have?",
            "document_id": "test-document",
        },
    )
    assert response.status_code == 401


def test_ask_resume_success(client, auth_headers, monkeypatch):
    monkeypatch.setattr(
        main,
        "answer_with_context",
        lambda **kwargs: "Your skills include Java and Python.",
    )

    response = client.post(
        "/ask-resume",
        headers=auth_headers,
        json={
            "question": "What skills do I have?",
            "document_id": "test-document",
        },
    )

    assert response.status_code == 200
    assert response.json()["answer"] == (
        "Your skills include Java and Python."
    )


def test_ask_resume_trims_question_and_document_id(
    client, auth_headers, monkeypatch
):
    captured = {}

    def fake_answer_with_context(question, document_id, user_id):
        captured["question"] = question
        captured["document_id"] = document_id
        captured["user_id"] = user_id
        return "Test answer"

    monkeypatch.setattr(
        main,
        "answer_with_context",
        fake_answer_with_context,
    )

    response = client.post(
        "/ask-resume",
        headers=auth_headers,
        json={
            "question": "  What are my skills?  ",
            "document_id": "  test-document  ",
        },
    )

    assert response.status_code == 200
    assert captured["question"] == "What are my skills?"
    assert captured["document_id"] == "test-document"
    assert captured["user_id"]


def test_ask_resume_handles_service_failure(
    client, auth_headers, monkeypatch
):
    def raise_error(**kwargs):
        raise RuntimeError("Retrieval failed")

    monkeypatch.setattr(
        main,
        "answer_with_context",
        raise_error,
    )

    response = client.post(
        "/ask-resume",
        headers=auth_headers,
        json={
            "question": "What skills do I have?",
            "document_id": "test-document",
        },
    )

    assert response.status_code == 500


def test_ask_resume_rate_limit(
    client, auth_headers, monkeypatch
):
    monkeypatch.setattr(
        main,
        "answer_with_context",
        lambda **kwargs: "Mock answer",
    )

    for _ in range(10):
        response = client.post(
            "/ask-resume",
            headers=auth_headers,
            json={
                "question": "What skills do I have?",
                "document_id": "test-document",
            },
        )
        assert response.status_code == 200

    response = client.post(
        "/ask-resume",
        headers=auth_headers,
        json={
            "question": "Explain my experience.",
            "document_id": "test-document",
        },
    )
    assert response.status_code == 429


# ---------------- CONVERSATION MESSAGE RATE LIMIT ----------------

def test_conversation_message_rate_limit(
    client, auth_headers, monkeypatch
):
    class FakeState:
        values = {}

    class FakeCareerGraph:
        def get_state(self, config):
            return FakeState()

        def invoke(self, graph_input, config):
            return {"response": "Mock career advice."}

    monkeypatch.setattr(
        main,
        "career_graph",
        FakeCareerGraph(),
    )

    create_response = client.post(
        "/conversations",
        headers=auth_headers,
    )
    assert create_response.status_code == 201

    thread_id = create_response.json()["thread_id"]

    for _ in range(10):
        response = client.post(
            f"/conversations/{thread_id}/messages",
            headers=auth_headers,
            json={"question": "How can I improve my Java skills?"},
        )
        assert response.status_code == 200

    response = client.post(
        f"/conversations/{thread_id}/messages",
        headers=auth_headers,
        json={"question": "How can I improve my SQL skills?"},
    )

    assert response.status_code == 429
