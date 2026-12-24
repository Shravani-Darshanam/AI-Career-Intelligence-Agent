
import importlib

import dotenv
import pytest


VALID_JWT_SECRET = "test-jwt-secret-that-is-at-least-32-bytes-long"


def reload_config(monkeypatch, gemini_key, jwt_key):
    # Prevent tests from loading the real .env file.
    monkeypatch.setattr(dotenv, "load_dotenv", lambda: None)

    if gemini_key is None:
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    else:
        monkeypatch.setenv("GEMINI_API_KEY", gemini_key)

    if jwt_key is None:
        monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    else:
        monkeypatch.setenv("JWT_SECRET_KEY", jwt_key)

    import config
    return importlib.reload(config)


def test_config_loads_valid_environment_variables(monkeypatch):
    config = reload_config(
        monkeypatch,
        "test-gemini-key",
        VALID_JWT_SECRET,
    )

    assert config.GEMINI_API_KEY == "test-gemini-key"
    assert config.JWT_SECRET_KEY == VALID_JWT_SECRET
    assert config.JWT_ALGORITHM == "HS256"
    assert config.ACCESS_TOKEN_EXPIRE_MINUTES == 30


@pytest.mark.parametrize("invalid_value", [
    None,
    "",
    "   ",
])
def test_config_rejects_missing_gemini_key(monkeypatch, invalid_value):
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        reload_config(
            monkeypatch,
            invalid_value,
            VALID_JWT_SECRET,
        )


@pytest.mark.parametrize("invalid_value", [
    None,
    "",
    "   ",
])
def test_config_rejects_missing_jwt_key(monkeypatch, invalid_value):
    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        reload_config(
            monkeypatch,
            "test-gemini-key",
            invalid_value,
        )


@pytest.mark.parametrize("weak_secret", [
    "short-secret",
    "a" * 31,
])
def test_config_rejects_weak_jwt_secret(monkeypatch, weak_secret):
    with pytest.raises(RuntimeError, match="32 bytes"):
        reload_config(
            monkeypatch,
            "test-gemini-key",
            weak_secret,
        )
