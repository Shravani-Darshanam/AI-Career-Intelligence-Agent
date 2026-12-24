
import os
import sqlite3
import uuid

from contextlib import contextmanager
from pathlib import Path


DATABASE_PATH = Path(os.getenv("DATABASE_PATH", str(Path(__file__).parent / "users.db")))
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


@contextmanager
def get_connection():
    """Provide a database connection with automatic cleanup."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        yield connection

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database():
    """Create the required database tables and indexes."""
    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                hashed_password TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversation_ownership (
                thread_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_conversation_ownership_user_id
            ON conversation_ownership(user_id)
        """)

        # Link Google identities to existing CareerIQ users.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS google_accounts (
                google_sub TEXT PRIMARY KEY,
                user_id TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)


# ---------------- USER OPERATIONS ----------------

def create_user(email: str, hashed_password: str) -> dict:
    """Create a user and return their public information."""
    user_id = str(uuid.uuid4())

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO users (id, email, hashed_password)
            VALUES (?, ?, ?)
            """,
            (user_id, email, hashed_password)
        )

        row = connection.execute(
            """
            SELECT id, email, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        return dict(row)


def get_user_by_email(email: str):
    """Find a user by email, including their password hash."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        return dict(row) if row else None


def get_user_by_id(user_id: str):
    """Find a user by ID without exposing their password hash."""
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT id, email, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        return dict(row) if row else None


# ---------------- GOOGLE ACCOUNT OPERATIONS ----------------

def get_user_by_google_sub(google_sub: str):
    """Find a CareerIQ user using Google's unique account ID."""
    initialize_database()

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT users.id, users.email, users.created_at
            FROM users
            INNER JOIN google_accounts
                ON users.id = google_accounts.user_id
            WHERE google_accounts.google_sub = ?
            """,
            (google_sub,)
        ).fetchone()

        return dict(row) if row else None


def create_google_user(
    email: str,
    hashed_password: str,
    google_sub: str
) -> dict:
    """Create a new CareerIQ user and link their Google identity."""
    user_id = str(uuid.uuid4())

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO users (id, email, hashed_password)
            VALUES (?, ?, ?)
            """,
            (user_id, email, hashed_password)
        )

        connection.execute(
            """
            INSERT INTO google_accounts (google_sub, user_id)
            VALUES (?, ?)
            """,
            (google_sub, user_id)
        )

        row = connection.execute(
            """
            SELECT id, email, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        return dict(row)


def link_google_account(user_id: str, google_sub: str):
    """Link a verified Google identity to an existing CareerIQ user."""
    initialize_database()

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO google_accounts (google_sub, user_id)
            VALUES (?, ?)
            """,
            (google_sub, user_id)
        )


# ---------------- CONVERSATION OWNERSHIP ----------------

def create_conversation_record(thread_id: str, user_id: str):
    """Associate a conversation with its owner."""
    initialize_database()

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO conversation_ownership (thread_id, user_id)
            VALUES (?, ?)
            """,
            (thread_id, user_id)
        )


def get_conversation_owner(thread_id: str):
    """Return the user ID that owns a conversation."""
    initialize_database()

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT user_id
            FROM conversation_ownership
            WHERE thread_id = ?
            """,
            (thread_id,)
        ).fetchone()

        return row["user_id"] if row else None


def list_user_conversations(user_id: str):
    """List conversation IDs belonging to a user."""
    initialize_database()

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT thread_id
            FROM conversation_ownership
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (user_id,)
        ).fetchall()

        return [row["thread_id"] for row in rows]


def delete_conversation_record(thread_id: str):
    """Delete a conversation ownership record."""
    initialize_database()

    with get_connection() as connection:
        connection.execute(
            """
            DELETE FROM conversation_ownership
            WHERE thread_id = ?
            """,
            (thread_id,)
        )


if __name__ == "__main__":
    initialize_database()
    print("User and conversation databases initialized successfully.")
