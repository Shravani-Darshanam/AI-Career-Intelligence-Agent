
import sqlite3

import pytest

import database


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    """Give each test its own temporary SQLite database."""
    test_db = tmp_path / "test_users.db"

    monkeypatch.setattr(database, "DATABASE_PATH", test_db)

    database.initialize_database()

    return test_db


def test_initialize_database_creates_tables(isolated_database):
    with database.get_connection() as connection:
        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

    table_names = {row["name"] for row in tables}

    assert "users" in table_names
    assert "conversation_ownership" in table_names


def test_create_user(isolated_database):
    user = database.create_user(
        "test@example.com",
        "hashed-password"
    )

    assert user["id"]
    assert user["email"] == "test@example.com"
    assert "hashed_password" not in user


def test_get_user_by_email(isolated_database):
    database.create_user(
        "test@example.com",
        "hashed-password"
    )

    user = database.get_user_by_email("TEST@example.com")

    assert user is not None
    assert user["email"] == "test@example.com"
    assert user["hashed_password"] == "hashed-password"


def test_get_user_by_id(isolated_database):
    created_user = database.create_user(
        "test@example.com",
        "hashed-password"
    )

    user = database.get_user_by_id(created_user["id"])

    assert user is not None
    assert user["id"] == created_user["id"]
    assert "hashed_password" not in user


def test_get_unknown_user_returns_none(isolated_database):
    assert database.get_user_by_email("unknown@example.com") is None
    assert database.get_user_by_id("unknown-id") is None


def test_duplicate_email_is_rejected_case_insensitively(
    isolated_database
):
    database.create_user(
        "test@example.com",
        "hashed-password"
    )

    with pytest.raises(sqlite3.IntegrityError):
        database.create_user(
            "TEST@EXAMPLE.COM",
            "another-hash"
        )


def test_create_and_get_conversation_owner(isolated_database):
    user = database.create_user(
        "test@example.com",
        "hashed-password"
    )

    thread_id = "thread-123"

    database.create_conversation_record(thread_id, user["id"])

    owner_id = database.get_conversation_owner(thread_id)

    assert owner_id == user["id"]


def test_list_user_conversations(isolated_database):
    user = database.create_user(
        "test@example.com",
        "hashed-password"
    )

    database.create_conversation_record("thread-1", user["id"])
    database.create_conversation_record("thread-2", user["id"])

    conversations = database.list_user_conversations(user["id"])

    assert set(conversations) == {"thread-1", "thread-2"}


def test_delete_conversation_record(isolated_database):
    user = database.create_user(
        "test@example.com",
        "hashed-password"
    )

    database.create_conversation_record("thread-123", user["id"])
    database.delete_conversation_record("thread-123")

    assert database.get_conversation_owner("thread-123") is None


def test_foreign_keys_are_enabled(isolated_database):
    with database.get_connection() as connection:
        result = connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()

    assert result[0] == 1


def test_deleting_user_cascades_to_conversations(isolated_database):
    user = database.create_user(
        "test@example.com",
        "hashed-password"
    )

    database.create_conversation_record("thread-123", user["id"])

    with database.get_connection() as connection:
        connection.execute(
            "DELETE FROM users WHERE id = ?",
            (user["id"],)
        )

    assert database.get_conversation_owner("thread-123") is None


def test_connection_is_closed_after_context(isolated_database):
    with database.get_connection() as connection:
        connection.execute("SELECT 1")

    with pytest.raises(sqlite3.ProgrammingError):
        connection.execute("SELECT 1")
