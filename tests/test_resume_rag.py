
import uuid

import pytest
from fastapi.testclient import TestClient

import main


def create_test_pdf(text="Resume: Java, Python, SQL"):
    import pymupdf

    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text((72, 72), text)

    contents = pdf.tobytes()
    pdf.close()

    return contents


@pytest.fixture
def client():
    return TestClient(main.app)


@pytest.fixture
def auth_headers(client):
    email = f"{uuid.uuid4().hex}@example.com"
    password = "StrongPass123"

    register_response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password
        }
    )

    assert register_response.status_code in (200, 201)

    login_response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


# ---------------- UPLOAD RESUME TESTS ----------------


def test_upload_resume_requires_authentication(client):
    response = client.post(
        "/upload-resume",
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 401


def test_upload_resume_success(client, auth_headers):
    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["filename"] == "resume.pdf"
    assert "extracted_text" in response.json()
    assert "Java" in response.json()["extracted_text"]


def test_upload_resume_rejects_non_pdf(client, auth_headers):
    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.txt",
                b"This is not a PDF",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400


def test_upload_resume_rejects_empty_file(client, auth_headers):
    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                b"",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400


def test_upload_resume_rejects_invalid_pdf(client, auth_headers):
    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                b"Not a valid PDF",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400


def test_upload_resume_rejects_oversized_file(
    client,
    auth_headers
):
    oversized_content = (
        b"%PDF-" + b"A" * main.MAX_UPLOAD_SIZE
    )

    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                oversized_content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 413


def test_upload_resume_rate_limit(client, auth_headers):
    pdf_content = create_test_pdf()

    for _ in range(10):
        response = client.post(
            "/upload-resume",
            headers=auth_headers,
            files={
                "file": (
                    "resume.pdf",
                    pdf_content,
                    "application/pdf"
                )
            }
        )

        assert response.status_code == 200

    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                pdf_content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 429


# ---------------- INDEX RESUME TESTS ----------------


def test_index_resume_requires_authentication(client):
    response = client.post(
        "/index-resume",
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 401


def test_index_resume_success(
    client,
    auth_headers,
    monkeypatch
):
    monkeypatch.setattr(
        main,
        "add_documents",
        lambda chunks, document_id, user_id: len(chunks)
    )

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "resume.pdf"
    assert data["chunks_indexed"] > 0
    assert data["document_id"]


def test_index_resume_rejects_non_pdf(client, auth_headers):
    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.txt",
                b"Not a PDF",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400


def test_index_resume_rejects_empty_file(client, auth_headers):
    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                b"",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400


def test_index_resume_rejects_invalid_pdf(client, auth_headers):
    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                b"Not a valid PDF",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400


def test_index_resume_rejects_empty_chunks(
    client,
    auth_headers,
    monkeypatch
):
    monkeypatch.setattr(
        main,
        "split_text",
        lambda text: ["", "   "]
    )

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400
    assert "valid chunks" in response.json()["detail"]


def test_index_resume_handles_service_failure(
    client,
    auth_headers,
    monkeypatch
):
    def failing_add_documents(**kwargs):
        raise RuntimeError("Vector database unavailable")

    monkeypatch.setattr(
        main,
        "add_documents",
        failing_add_documents
    )

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                create_test_pdf(),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 500


def test_index_resume_rejects_oversized_file(
    client,
    auth_headers
):
    oversized_content = (
        b"%PDF-" + b"A" * main.MAX_UPLOAD_SIZE
    )

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                oversized_content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 413


def test_index_resume_rate_limit(
    client,
    auth_headers,
    monkeypatch
):
    monkeypatch.setattr(
        main,
        "add_documents",
        lambda chunks, document_id, user_id: len(chunks)
    )

    pdf_content = create_test_pdf()

    for _ in range(10):
        response = client.post(
            "/index-resume",
            headers=auth_headers,
            files={
                "file": (
                    "resume.pdf",
                    pdf_content,
                    "application/pdf"
                )
            }
        )

        assert response.status_code == 200

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                pdf_content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 429


# ---------------- ASK RESUME TESTS ----------------


def test_ask_resume_requires_authentication(client):
    response = client.post(
        "/ask-resume",
        json={
            "document_id": "test-document",
            "question": "What are my skills?"
        }
    )

    assert response.status_code == 401


def test_ask_resume_success(
    client,
    auth_headers,
    monkeypatch
):
    monkeypatch.setattr(
        main,
        "answer_with_context",
        lambda question, document_id, user_id: (
            "Your resume mentions Java, Python and SQL."
        )
    )

    response = client.post(
        "/ask-resume",
        headers=auth_headers,
        json={
            "document_id": "test-document",
            "question": "What are my skills?"
        }
    )

    assert response.status_code == 200
    assert "Java" in response.json()["answer"]


def test_ask_resume_trims_question_and_document_id(
    client,
    auth_headers,
    monkeypatch
):
    captured = {}

    def fake_answer(question, document_id, user_id):
        captured["question"] = question
        captured["document_id"] = document_id
        captured["user_id"] = user_id
        return "Test answer"

    monkeypatch.setattr(
        main,
        "answer_with_context",
        fake_answer
    )

    response = client.post(
        "/ask-resume",
        headers=auth_headers,
        json={
            "document_id": "  test-document  ",
            "question": "  What are my skills?  "
        }
    )

    assert response.status_code == 200
    assert captured["question"] == "What are my skills?"
    assert captured["document_id"] == "test-document"
    assert captured["user_id"]


def test_ask_resume_handles_service_failure(
    client,
    auth_headers,
    monkeypatch
):
    def failing_answer(**kwargs):
        raise RuntimeError("Retrieval service unavailable")

    monkeypatch.setattr(
        main,
        "answer_with_context",
        failing_answer
    )

    response = client.post(
        "/ask-resume",
        headers=auth_headers,
        json={
            "document_id": "test-document",
            "question": "What are my skills?"
        }
    )

    assert response.status_code == 500
