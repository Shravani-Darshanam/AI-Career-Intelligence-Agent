
import uuid

import pymupdf
import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(monkeypatch):
    class FakeResponse:
        text = "Resume analysis completed successfully."

    class FakeModels:
        def generate_content(self, model, contents):
            return FakeResponse()

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(main, "client", FakeClient())

    return TestClient(main.app)


@pytest.fixture
def auth_headers(client):
    email = f"resume_analysis_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123"

    registration = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert registration.status_code == 201, registration.text

    login = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert login.status_code == 200, login.text

    token = login.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def valid_pdf():
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text(
        (72, 72),
        "Shravani Darshanam\nJava Developer\nSkills: Java, SQL",
    )

    pdf_bytes = document.tobytes()
    document.close()

    return pdf_bytes


def test_analyze_resume_requires_authentication(client, valid_pdf):
    response = client.post(
        "/analyze-resume",
        files={
            "file": (
                "resume.pdf",
                valid_pdf,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 401


def test_analyze_resume_success(client, auth_headers, valid_pdf):
    response = client.post(
        "/analyze-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                valid_pdf,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "resume.pdf"
    assert data["analysis"] == (
        "Resume analysis completed successfully."
    )
    assert data["message"] == "Resume analyzed successfully."


def test_analyze_resume_rejects_non_pdf(client, auth_headers):
    response = client.post(
        "/analyze-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.txt",
                b"Some resume text",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Please upload a PDF file."
    )


def test_analyze_resume_rejects_empty_file(client, auth_headers):
    response = client.post(
        "/analyze-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                b"",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "The uploaded file is empty."
    )


def test_analyze_resume_rejects_invalid_pdf(client, auth_headers):
    response = client.post(
        "/analyze-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                b"This is not a PDF file.",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Please upload a valid PDF file."
    )


def test_analyze_resume_rejects_pdf_without_readable_text(
    client,
    auth_headers,
):
    document = pymupdf.open()
    document.new_page()
    pdf_bytes = document.tobytes()
    document.close()

    response = client.post(
        "/analyze-resume",
        headers=auth_headers,
        files={
            "file": (
                "empty_text.pdf",
                pdf_bytes,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "No readable text found in the PDF."
    )


def test_analyze_resume_handles_empty_gemini_response(
    client,
    auth_headers,
    valid_pdf,
    monkeypatch,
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
        "/analyze-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                valid_pdf,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Gemini returned an empty response."
    )


def test_analyze_resume_handles_gemini_failure(
    client,
    auth_headers,
    valid_pdf,
    monkeypatch,
):
    class FakeModels:
        def generate_content(self, model, contents):
            raise RuntimeError("Mock Gemini failure")

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(main, "client", FakeClient())

    response = client.post(
        "/analyze-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                valid_pdf,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Unable to analyze the resume."
    )


def test_analyze_resume_rejects_oversized_pdf(
    client,
    auth_headers,
    monkeypatch,
):
    monkeypatch.setattr(main, "MAX_UPLOAD_SIZE", 100)

    response = client.post(
        "/analyze-resume",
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
    assert response.json()["detail"] == (
        "PDF file must not exceed 10 MB."
    )


def test_analyze_resume_rate_limit(
    client,
    auth_headers,
    valid_pdf,
):
    for _ in range(10):
        response = client.post(
            "/analyze-resume",
            headers=auth_headers,
            files={
                "file": (
                    "resume.pdf",
                    valid_pdf,
                    "application/pdf",
                )
            },
        )

        assert response.status_code == 200

    response = client.post(
        "/analyze-resume",
        headers=auth_headers,
        files={
            "file": (
                "resume.pdf",
                valid_pdf,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 429
