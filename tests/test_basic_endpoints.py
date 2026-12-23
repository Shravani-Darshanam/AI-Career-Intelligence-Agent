
from fastapi.testclient import TestClient

import main


def test_home_endpoint():
    client = TestClient(main.app)

    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Our AI Career Agent is running!"
    }
    assert response.headers["content-type"].startswith(
        "application/json"
    )


def test_health_endpoint():
    client = TestClient(main.app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy"
    }
    assert response.headers["content-type"].startswith(
        "application/json"
    )
