
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import HumanMessage, AIMessage

import database
import main


class FakeCareerGraph:
    """Simulates LangGraph without calling Gemini."""

    def __init__(self):
        self.threads = {}

    def get_state(self, config):
        thread_id = config["configurable"]["thread_id"]
        values = self.threads.get(thread_id, {})

        return SimpleNamespace(values=values)

    def invoke(self, graph_input, config):
        thread_id = config["configurable"]["thread_id"]

        existing_values = self.threads.get(thread_id, {})
        messages = list(existing_values.get("messages", []))

        messages.extend(graph_input.get("messages", []))

        answer = f"Test assistant response to: {graph_input['question']}"
        messages.append(AIMessage(content=answer))

        updated_values = {
            **existing_values,
            **graph_input,
            "messages": messages,
            "response": answer,
        }

        self.threads[thread_id] = updated_values

        return updated_values


class FakeMemory:
    def __init__(self, fake_graph):
        self.fake_graph = fake_graph

    def delete_thread(self, thread_id):
        self.fake_graph.threads.pop(thread_id, None)


@pytest.fixture
def client(monkeypatch):
    # Reset the isolated test database.
    with database.get_connection() as connection:
        connection.execute("DELETE FROM conversation_ownership")
        connection.execute("DELETE FROM users")

    fake_graph = FakeCareerGraph()

    monkeypatch.setattr(main, "career_graph", fake_graph)
    monkeypatch.setattr(main, "memory", FakeMemory(fake_graph))

    return TestClient(main.app)


def register_and_login(client, email):
    registration = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "StrongPass123",
        },
    )

    assert registration.status_code == 201

    login = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "StrongPass123",
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def create_test_conversation(client, headers):
    response = client.post(
        "/conversations",
        headers=headers,
    )

    assert response.status_code == 201

    return response.json()["thread_id"]


def test_create_conversation(client):
    headers = register_and_login(
        client, "conversation1@example.com"
    )

    response = client.post(
        "/conversations",
        headers=headers,
    )

    assert response.status_code == 201
    assert "thread_id" in response.json()


def test_send_message(client):
    headers = register_and_login(
        client, "conversation2@example.com"
    )

    thread_id = create_test_conversation(client, headers)

    response = client.post(
        f"/conversations/{thread_id}/messages",
        headers=headers,
        json={"question": "How should I learn Java?"},
    )

    assert response.status_code == 200
    assert response.json()["question"] == "How should I learn Java?"
    assert "Test assistant response" in response.json()["answer"]


def test_list_conversations(client):
    headers = register_and_login(
        client, "conversation3@example.com"
    )

    thread_id = create_test_conversation(client, headers)

    client.post(
        f"/conversations/{thread_id}/messages",
        headers=headers,
        json={"question": "Give me career guidance."},
    )

    response = client.get(
        "/conversations",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_conversations"] == 1
    assert response.json()["conversations"][0]["thread_id"] == thread_id


def test_get_conversation_history(client):
    headers = register_and_login(
        client, "conversation4@example.com"
    )

    thread_id = create_test_conversation(client, headers)

    client.post(
        f"/conversations/{thread_id}/messages",
        headers=headers,
        json={"question": "What is Python?"},
    )

    response = client.get(
        f"/conversations/{thread_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["message_count"] == 2
    assert response.json()["messages"][0]["content"] == "What is Python?"


def test_delete_conversation(client):
    headers = register_and_login(
        client, "conversation5@example.com"
    )

    thread_id = create_test_conversation(client, headers)

    client.post(
        f"/conversations/{thread_id}/messages",
        headers=headers,
        json={"question": "Explain backend development."},
    )

    response = client.delete(
        f"/conversations/{thread_id}",
        headers=headers,
    )

    assert response.status_code == 200

    history_response = client.get(
        f"/conversations/{thread_id}",
        headers=headers,
    )

    assert history_response.status_code == 404


def test_user_cannot_access_another_users_conversation(client):
    user_one_headers = register_and_login(
        client, "owner@example.com"
    )

    user_two_headers = register_and_login(
        client, "another@example.com"
    )

    thread_id = create_test_conversation(
        client, user_one_headers
    )

    message_response = client.post(
        f"/conversations/{thread_id}/messages",
        headers=user_two_headers,
        json={"question": "Can I access this conversation?"},
    )

    history_response = client.get(
        f"/conversations/{thread_id}",
        headers=user_two_headers,
    )

    delete_response = client.delete(
        f"/conversations/{thread_id}",
        headers=user_two_headers,
    )

    assert message_response.status_code == 404
    assert history_response.status_code == 404
    assert delete_response.status_code == 404


def test_users_only_see_their_own_conversations(client):
    user_one_headers = register_and_login(
        client, "firstuser@example.com"
    )

    user_two_headers = register_and_login(
        client, "seconduser@example.com"
    )

    first_thread = create_test_conversation(
        client, user_one_headers
    )

    second_thread = create_test_conversation(
        client, user_two_headers
    )

    client.post(
        f"/conversations/{first_thread}/messages",
        headers=user_one_headers,
        json={"question": "My first conversation."},
    )

    client.post(
        f"/conversations/{second_thread}/messages",
        headers=user_two_headers,
        json={"question": "My second conversation."},
    )

    first_response = client.get(
        "/conversations",
        headers=user_one_headers,
    )

    second_response = client.get(
        "/conversations",
        headers=user_two_headers,
    )

    first_ids = [
        item["thread_id"]
        for item in first_response.json()["conversations"]
    ]

    second_ids = [
        item["thread_id"]
        for item in second_response.json()["conversations"]
    ]

    assert first_thread in first_ids
    assert second_thread not in first_ids

    assert second_thread in second_ids
    assert first_thread not in second_ids


def test_conversation_requires_authentication(client):
    response = client.post("/conversations")

    assert response.status_code == 401


def test_empty_conversation_is_not_listed(client):
    headers = register_and_login(
        client, "emptyconversation@example.com"
    )

    create_test_conversation(client, headers)

    response = client.get(
        "/conversations",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_conversations"] == 0

def test_send_message_preserves_existing_optional_context(client):
    headers = register_and_login(
        client, "contextpreservation@example.com"
    )

    thread_id = create_test_conversation(client, headers)

    first_response = client.post(
        f"/conversations/{thread_id}/messages",
        headers=headers,
        json={
            "question": "Analyze my career goals.",
            "job_description": "Java Backend Developer role",
            "resume_text": "I know Java and SQL.",
        },
    )

    assert first_response.status_code == 200

    second_response = client.post(
        f"/conversations/{thread_id}/messages",
        headers=headers,
        json={
            "question": "What skills should I improve?"
        },
    )

    assert second_response.status_code == 200

    saved_context = main.career_graph.threads[thread_id]

    assert saved_context["job_description"] == (
        "Java Backend Developer role"
    )
    assert saved_context["resume_text"] == (
        "I know Java and SQL."
    )

def test_send_message_clears_previous_placeholder_context(
    client, monkeypatch
):
    headers = register_and_login(
        client, "placeholdercontext@example.com"
    )

    thread_id = create_test_conversation(client, headers)

    fake_graph = main.career_graph

    fake_graph.threads[thread_id] = {
        "messages": [],
        "question": "Previous question",
        "response": "Previous response",
        "job_description": "string",
        "resume_text": "N/A",
        "user_id": "test-user",
    }

    response = client.post(
        f"/conversations/{thread_id}/messages",
        headers=headers,
        json={"question": "What should I learn next?"},
    )

    assert response.status_code == 200

    saved_context = fake_graph.threads[thread_id]

    assert saved_context["job_description"] == ""
    assert saved_context["resume_text"] == ""
