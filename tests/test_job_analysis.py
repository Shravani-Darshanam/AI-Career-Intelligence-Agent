
import uuid

import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        main,
        "analyze_job_description",
        lambda job_description: {
            "required_skills": ["Java", "Spring Boot", "SQL"],
            "experience": "Entry level",
            "responsibilities": ["Develop backend APIs"],
        },
    )

    return TestClient(main.app)


@pytest.fixture
def auth_headers(client):
    from tests.test_conversations import register_and_login

    unique_email = f"job_{uuid.uuid4().hex}@example.com"

    return register_and_login(client, unique_email)


def test_analyze_job_requires_authentication(client):
    response = client.post(
        "/analyze-job",
        json={
            "job_description": "Java backend developer required."
        },
    )

    assert response.status_code == 401


def test_analyze_job_success(client, auth_headers):
    response = client.post(
        "/analyze-job",
        headers=auth_headers,
        json={
            "job_description": (
                "We are looking for a Java developer "
                "with Spring Boot and SQL knowledge."
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["analysis"]["required_skills"] == [
        "Java",
        "Spring Boot",
        "SQL",
    ]

    assert data["analysis"]["experience"] == "Entry level"

    assert data["message"] == (
        "Job description analyzed successfully."
    )


def test_analyze_job_rejects_empty_description(
    client, auth_headers
):
    response = client.post(
        "/analyze-job",
        headers=auth_headers,
        json={"job_description": ""},
    )

    assert response.status_code == 422


def test_analyze_job_rejects_whitespace_description(
    client, auth_headers
):
    response = client.post(
        "/analyze-job",
        headers=auth_headers,
        json={"job_description": "     "},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Job description cannot be empty."
    )


def test_analyze_job_rejects_missing_description(
    client, auth_headers
):
    response = client.post(
        "/analyze-job",
        headers=auth_headers,
        json={},
    )

    assert response.status_code == 422


def test_analyze_job_rejects_description_over_limit(
    client, auth_headers
):
    response = client.post(
        "/analyze-job",
        headers=auth_headers,
        json={"job_description": "A" * 15001},
    )

    assert response.status_code == 422


def test_analyze_job_handles_service_value_error(
    client, auth_headers, monkeypatch
):
    def raise_value_error(job_description):
        raise ValueError("Invalid job description.")

    monkeypatch.setattr(
        main,
        "analyze_job_description",
        raise_value_error,
    )

    response = client.post(
        "/analyze-job",
        headers=auth_headers,
        json={
            "job_description": "Java developer required."
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Invalid job description."
    )


def test_analyze_job_handles_service_failure(
    client, auth_headers, monkeypatch
):
    def raise_error(job_description):
        raise RuntimeError("Mock analysis failure")

    monkeypatch.setattr(
        main,
        "analyze_job_description",
        raise_error,
    )

    response = client.post(
        "/analyze-job",
        headers=auth_headers,
        json={
            "job_description": "Java developer required."
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Unable to analyze the job description."
    )


def test_analyze_job_rate_limit(client, auth_headers):
    for _ in range(10):
        response = client.post(
            "/analyze-job",
            headers=auth_headers,
            json={
                "job_description": (
                    "Java developer with Spring Boot knowledge."
                )
            },
        )

        assert response.status_code == 200

    response = client.post(
        "/analyze-job",
        headers=auth_headers,
        json={
            "job_description": "Python developer required."
        },
    )

    assert response.status_code == 429
