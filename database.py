
import sqlite3
import uuid
from pathlib import Path

DATABASE_PATH = Path(__file__).parent / "users.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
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


def create_user(email: str, hashed_password: str) -> dict:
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
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        return dict(row) if row else None


def get_user_by_id(user_id: str):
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


# ---------------- CONVERSATION OWNERSHIP ----------------

def create_conversation_record(thread_id: str, user_id: str):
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
