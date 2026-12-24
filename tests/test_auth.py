
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

import auth_routes
from auth import hash_password, verify_password
from config import JWT_SECRET_KEY, JWT_ALGORITHM
from rate_limiter import limiter


@pytest.fixture
def client(monkeypatch):
    users = {}

    def fake_initialize_database():
        pass

    def fake_create_user(email, hashed_password):
        normalized_email = email.strip().lower()

        if normalized_email in users:
            raise sqlite3.IntegrityError("Duplicate email")

        user_id = str(uuid.uuid4())

        user = {
            "id": user_id,
            "email": normalized_email,
            "hashed_password": hashed_password,
            "created_at": datetime.now().isoformat(),
        }

        users[normalized_email] = user

        return {
            "id": user_id,
            "email": normalized_email,
            "created_at": user["created_at"],
        }

    def fake_get_user_by_email(email):
        return users.get(email.strip().lower())

    def fake_get_user_by_id(user_id):
        for user in users.values():
            if user["id"] == user_id:
                return {
                    "id": user["id"],
                    "email": user["email"],
                    "created_at": user["created_at"],
                }
        return None

    monkeypatch.setattr(
        auth_routes, "initialize_database", fake_initialize_database
    )
    monkeypatch.setattr(auth_routes, "create_user", fake_create_user)
    monkeypatch.setattr(
        auth_routes, "get_user_by_email", fake_get_user_by_email
    )
    monkeypatch.setattr(
        auth_routes, "get_user_by_id", fake_get_user_by_id
    )

    app = FastAPI()
    app.state.limiter = limiter
    app.add_exception_handler(
        RateLimitExceeded,
        _rate_limit_exceeded_handler,
    )
    app.include_router(auth_routes.router)

    return TestClient(app)


# ---------------- REGISTRATION TESTS ----------------

def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 201
    assert response.json()["user"]["email"] == "test@example.com"


def test_duplicate_registration(client):
    payload = {
        "email": "test@example.com",
        "password": "StrongPass123",
    }

    first_response = client.post("/auth/register", json=payload)
    second_response = client.post("/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_invalid_email_registration(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "invalid-email",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 422


def test_short_password_registration(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "short",
        },
    )

    assert response.status_code == 422


# ---------------- LOGIN TESTS ----------------

def test_login_success(client):
    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "StrongPass123",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "StrongPass123",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "WrongPass123",
        },
    )

    assert response.status_code == 401


def test_login_normalizes_email(client):
    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "StrongPass123",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "  TEST@EXAMPLE.COM  ",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 200


def test_login_rejects_invalid_email(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "invalid-email",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 422


def test_login_returns_configured_token_expiry(client):
    client.post(
        "/auth/register",
        json={
            "email": "expiry@example.com",
            "password": "StrongPass123",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "expiry@example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 200
    assert response.json()["expires_in"] == (
        auth_routes.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


# ---------------- AUTHENTICATION TESTS ----------------

def test_auth_me_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_auth_me_with_valid_token(client):
    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "StrongPass123",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "StrongPass123",
        },
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["user"]["email"] == "test@example.com"


def test_auth_me_with_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_auth_me_rejects_expired_token(client):
    token = jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "iat": datetime.now(timezone.utc) - timedelta(minutes=5),
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_auth_me_rejects_wrong_signing_secret(client):
    token = jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        "incorrect-test-secret-that-is-at-least-32-bytes-long",
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_auth_me_rejects_token_without_subject(client):
    token = jwt.encode(
        {
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_auth_me_rejects_deleted_user(client):
    token = jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


# ---------------- PASSWORD HASHING TESTS ----------------

def test_hash_password_rejects_empty_password():
    with pytest.raises(ValueError):
        hash_password("")


def test_password_hash_is_not_plain_text():
    password = "StrongPass123"
    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("WrongPass123", hashed)


# ---------------- RATE LIMIT TESTS ----------------

def test_register_rate_limit(client):
    for index in range(5):
        response = client.post(
            "/auth/register",
            json={
                "email": f"rate_limit_{index}_{uuid.uuid4().hex}@example.com",
                "password": "StrongPass123",
            },
        )

        assert response.status_code == 201

    sixth_response = client.post(
        "/auth/register",
        json={
            "email": f"rate_limit_sixth_{uuid.uuid4().hex}@example.com",
            "password": "StrongPass123",
        },
    )

    assert sixth_response.status_code == 429


def test_login_rate_limit(client):
    email = f"login_limit_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123"

    registration = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert registration.status_code == 201

    for _ in range(5):
        response = client.post(
            "/auth/login",
            json={
                "email": email,
                "password": password,
            },
        )

        assert response.status_code == 200

    sixth_response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert sixth_response.status_code == 429
