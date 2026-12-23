
import uuid

import pytest
import pymupdf
from fastapi.testclient import TestClient

import main


def create_test_pdf(text="Resume: Java, Python, SQL"):
    """Create a small PDF in memory for testing."""
    pdf = pymupdf.open()
    page = pdf.new_page()

    if text:
        page.insert_text((72, 72), text)

    pdf_bytes = pdf.tobytes()
    pdf.close()

    return pdf_bytes


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        main,
        "split_text",
        lambda text: ["Resume chunk one", "Resume chunk two"],
    )

    monkeypatch.setattr(
        main,
        "add_documents",
        lambda **kwargs: len(kwargs["chunks"]),
    )

    monkeypatch.setattr(
        main,
        "answer_with_context",
        lambda **kwargs: "Mocked resume answer.",
    )

    return TestClient(main.app)


@pytest.fixture
def auth_headers(client):
    from tests.test_conversations import register_and_login

    unique_email = f"resume_{uuid.uuid4().hex}@example.com"

    return register_and_login(client, unique_email)


# -------------------------
# Resume upload tests
# -------------------------

def test_upload_resume_requires_authentication(client):
    response = client.post(
        "/upload-resume",
        files={"file": ("resume.pdf", b"%PDF-test", "application/pdf")},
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
        files={"file": ("resume.pdf", b"not a pdf", "application/pdf")},
    )

    assert response.status_code == 400


def test_upload_resume_successfully_extracts_text(client, auth_headers):
    pdf_bytes = create_test_pdf(
        "Professional Experience: Java and Python"
    )

    response = client.post(
        "/upload-resume",
        headers=auth_headers,
        files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "resume.pdf"
    assert data["total_pages"] == 1
    assert "Java and Python" in data["extracted_text"]
    assert data["message"] == "Resume uploaded and processed successfully."


# -------------------------
# Resume indexing tests
# -------------------------

def test_index_resume_requires_authentication(client):
    response = client.post(
        "/index-resume",
        files={"file": ("resume.pdf", b"%PDF-test", "application/pdf")},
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
        files={"file": ("resume.pdf", b"invalid pdf", "application/pdf")},
    )

    assert response.status_code == 400


def test_index_resume_successfully_indexes_pdf(
    client, auth_headers, monkeypatch
):
    pdf_bytes = create_test_pdf(
        "Skills: Java, Python, SQL"
    )

    captured = {}

    def fake_split_text(text):
        captured["text"] = text
        return ["Chunk one", "Chunk two"]

    def fake_add_documents(**kwargs):
        captured["documents"] = kwargs
        return len(kwargs["chunks"])

    monkeypatch.setattr(main, "split_text", fake_split_text)
    monkeypatch.setattr(main, "add_documents", fake_add_documents)

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "resume.pdf"
    assert data["total_pages"] == 1
    assert data["chunks_indexed"] == 2
    assert data["document_id"]
    assert data["user_id"]

    assert "Java, Python, SQL" in captured["text"]
    assert captured["documents"]["chunks"] == ["Chunk one", "Chunk two"]
    assert captured["documents"]["document_id"] == data["document_id"]
    assert captured["documents"]["user_id"] == data["user_id"]


def test_index_resume_rejects_pdf_without_readable_text(
    client, auth_headers
):
    pdf_bytes = create_test_pdf(text="")

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "No readable text found in the PDF."


def test_index_resume_rejects_empty_chunks(
    client, auth_headers, monkeypatch
):
    pdf_bytes = create_test_pdf("Resume with readable text")

    monkeypatch.setattr(main, "split_text", lambda text: [])

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Unable to create chunks from the resume."
    )


def test_index_resume_handles_service_failure(
    client, auth_headers, monkeypatch
):
    pdf_bytes = create_test_pdf("Resume with readable text")

    def raise_error(**kwargs):
        raise RuntimeError("Mock indexing failure")

    monkeypatch.setattr(main, "add_documents", raise_error)

    response = client.post(
        "/index-resume",
        headers=auth_headers,
        files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Unable to index the resume."


# -------------------------
# Ask resume tests
# -------------------------

def test_ask_resume_requires_authentication(client):
    response = client.post(
        "/ask-resume",
        json={
            "document_id": "test-document",
            "question": "What skills are in my resume?",
        },
    )

    assert response.status_code == 401


def test_ask_resume_returns_answer(client, auth_headers):
    response = client.post(
        "/ask-resume",
        headers=auth_headers,
        json={
            "document_id": "test-document",
            "question": "What skills are in my resume?",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["document_id"] == "test-document"
    assert data["question"] == "What skills are in my resume?"
    assert data["answer"] == "Mocked resume answer."


def test_ask_resume_trims_question_and_document_id(client, auth_headers):
    response = client.post(
        "/ask-resume",
        headers=auth_headers,
        json={
            "document_id": "  test-document  ",
            "question": "  What is my experience?  ",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["document_id"] == "test-document"
    assert data["question"] == "What is my experience?"


def test_ask_resume_handles_service_failure(client, auth_headers, monkeypatch):
    def raise_error(**kwargs):
        raise RuntimeError("Mock RAG failure")

    monkeypatch.setattr(
        main,
        "answer_with_context",
        raise_error,
    )

    response = client.post(
        "/ask-resume",
        headers=auth_headers,
        json={
            "document_id": "test-document",
            "question": "Explain my experience.",
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Unable to answer the resume question."
