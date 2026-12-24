
import uuid

import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        main,
        "analyze_skill_gap",
        lambda resume_text, job_description: {
            "matching_skills": ["Java", "SQL"],
            "missing_skills": ["Spring Boot"],
            "recommendations": ["Learn Spring Boot"],
        },
    )

    return TestClient(main.app)


@pytest.fixture
def auth_headers(client):
    from tests.test_conversations import register_and_login

    unique_email = f"skillgap_{uuid.uuid4().hex}@example.com"

    return register_and_login(client, unique_email)


def test_skill_gap_requires_authentication(client):
    response = client.post(
        "/analyze-skill-gap",
        json={
            "resume_text": "Java and SQL",
            "job_description": "Java developer required.",
        },
    )

    assert response.status_code == 401


def test_skill_gap_success(client, auth_headers):
    response = client.post(
        "/analyze-skill-gap",
        headers=auth_headers,
        json={
            "resume_text": "I know Java and SQL.",
            "job_description": (
                "Looking for Java, SQL and Spring Boot skills."
            ),
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["skill_gap_analysis"]["matching_skills"] == [
        "Java",
        "SQL",
    ]

    assert data["skill_gap_analysis"]["missing_skills"] == [
        "Spring Boot",
    ]

    assert data["message"] == (
        "Skill gap analysis completed successfully."
    )


def test_skill_gap_rejects_empty_resume(
    client, auth_headers
):
    response = client.post(
        "/analyze-skill-gap",
        headers=auth_headers,
        json={
            "resume_text": "",
            "job_description": "Java developer required.",
        },
    )

    assert response.status_code == 422


def test_skill_gap_rejects_whitespace_resume(
    client, auth_headers
):
    response = client.post(
        "/analyze-skill-gap",
        headers=auth_headers,
        json={
            "resume_text": "   ",
            "job_description": "Java developer required.",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Resume text cannot be empty."
    )


def test_skill_gap_rejects_empty_job_description(
    client, auth_headers
):
    response = client.post(
        "/analyze-skill-gap",
        headers=auth_headers,
        json={
            "resume_text": "Java and SQL",
            "job_description": "",
        },
    )

    assert response.status_code == 422


def test_skill_gap_rejects_whitespace_job_description(
    client, auth_headers
):
    response = client.post(
        "/analyze-skill-gap",
        headers=auth_headers,
        json={
            "resume_text": "Java and SQL",
            "job_description": "   ",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Job description cannot be empty."
    )


def test_skill_gap_rejects_missing_fields(
    client, auth_headers
):
    response = client.post(
        "/analyze-skill-gap",
        headers=auth_headers,
        json={},
    )

    assert response.status_code == 422


def test_skill_gap_rejects_resume_over_limit(
    client, auth_headers
):
    response = client.post(
        "/analyze-skill-gap",
        headers=auth_headers,
        json={
            "resume_text": "A" * 20001,
            "job_description": "Java developer required.",
        },
    )

    assert response.status_code == 422


def test_skill_gap_rejects_job_description_over_limit(
    client, auth_headers
):
    response = client.post(
        "/analyze-skill-gap",
        headers=auth_headers,
        json={
            "resume_text": "Java and SQL",
            "job_description": "A" * 15001,
        },
    )

    assert response.status_code == 422


def test_skill_gap_handles_service_value_error(
    client, auth_headers, monkeypatch
):
    def raise_value_error(resume_text, job_description):
        raise ValueError("Invalid skill gap input.")

    monkeypatch.setattr(
        main,
        "analyze_skill_gap",
        raise_value_error,
    )

    response = client.post(
        "/analyze-skill-gap",
        headers=auth_headers,
        json={
            "resume_text": "Java and SQL",
            "job_description": "Java developer required.",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Invalid skill gap input."
    )


def test_skill_gap_handles_service_failure(
    client, auth_headers, monkeypatch
):
    def raise_error(resume_text, job_description):
        raise RuntimeError("Mock skill gap failure")

    monkeypatch.setattr(
        main,
        "analyze_skill_gap",
        raise_error,
    )

    response = client.post(
        "/analyze-skill-gap",
        headers=auth_headers,
        json={
            "resume_text": "Java and SQL",
            "job_description": "Java developer required.",
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Unable to perform skill gap analysis."
    )


def test_skill_gap_rate_limit(client, auth_headers):
    for _ in range(10):
        response = client.post(
            "/analyze-skill-gap",
            headers=auth_headers,
            json={
                "resume_text": "Java and SQL",
                "job_description": "Java developer required.",
            },
        )

        assert response.status_code == 200

    response = client.post(
        "/analyze-skill-gap",
        headers=auth_headers,
        json={
            "resume_text": "Python",
            "job_description": "Python developer required.",
        },
    )

    assert response.status_code == 429
