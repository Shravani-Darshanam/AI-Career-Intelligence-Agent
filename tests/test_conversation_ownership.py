
import uuid
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage, HumanMessage

import main


# --------------------------------------------------
# Fake LangGraph workflow
# --------------------------------------------------

class FakeGraph:
    def __init__(self):
        self.states = {}

    def get_state(self, config):
        thread_id = config["configurable"]["thread_id"]
        messages = self.states.get(thread_id, [])

        return SimpleNamespace(
            values={"messages": messages} if messages else {}
        )

    def invoke(self, graph_input, config):
        thread_id = config["configurable"]["thread_id"]

        messages = list(self.states.get(thread_id, []))

        question = graph_input["messages"][-1].content
        answer = "This is a test response."

        messages.append(HumanMessage(content=question))
        messages.append(AIMessage(content=answer))

        self.states[thread_id] = messages

        return {
            "messages": messages,
            "response": answer,
        }


class FakeMemory:
    def __init__(self, fake_graph):
        self.fake_graph = fake_graph

    def delete_thread(self, thread_id):
        self.fake_graph.states.pop(thread_id, None)


# --------------------------------------------------
# Fixtures
# --------------------------------------------------

@pytest.fixture
def fake_graph(monkeypatch):
    graph = FakeGraph()
    memory = FakeMemory(graph)

    monkeypatch.setattr(main, "career_graph", graph)
    monkeypatch.setattr(main, "memory", memory)

    return graph


@pytest.fixture
def client():
    with TestClient(main.app) as test_client:
        yield test_client


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def register_and_login(client, email):
    password = "StrongPass123"

    register_response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def create_conversation(client, headers):
    response = client.post(
        "/conversations",
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()["thread_id"]


def send_message(client, headers, thread_id):
    return client.post(
        f"/conversations/{thread_id}/messages",
        headers=headers,
        json={
            "question": "Help me understand my career options."
        },
    )


# --------------------------------------------------
# Tests
# --------------------------------------------------

def test_conversation_endpoints_require_authentication(client):
    responses = [
        client.post("/conversations"),
        client.get("/conversations"),
        client.get("/conversations/unknown-thread"),
        client.post(
            "/conversations/unknown-thread/messages",
            json={"question": "Hello"},
        ),
        client.delete("/conversations/unknown-thread"),
    ]

    for response in responses:
        assert response.status_code == 401


def test_user_can_create_and_list_conversations(
    client, fake_graph
):
    headers = register_and_login(
        client,
        f"user_{uuid.uuid4().hex}@example.com",
    )

    thread_id = create_conversation(client, headers)

    response = client.get(
        "/conversations",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_conversations"] == 0

    message_response = send_message(
        client,
        headers,
        thread_id,
    )

    assert message_response.status_code == 200
    assert message_response.json()["answer"] == "This is a test response."

    response = client.get(
        "/conversations",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_conversations"] == 1
    assert response.json()["conversations"][0]["thread_id"] == thread_id


def test_conversation_lifecycle(client, fake_graph):
    headers = register_and_login(
        client,
        f"user_{uuid.uuid4().hex}@example.com",
    )

    thread_id = create_conversation(client, headers)

    message_response = send_message(
        client,
        headers,
        thread_id,
    )

    assert message_response.status_code == 200

    history_response = client.get(
        f"/conversations/{thread_id}",
        headers=headers,
    )

    assert history_response.status_code == 200
    assert len(history_response.json()["messages"]) == 2

    delete_response = client.delete(
        f"/conversations/{thread_id}",
        headers=headers,
    )

    assert delete_response.status_code == 200
    assert thread_id not in fake_graph.states

    history_response = client.get(
        f"/conversations/{thread_id}",
        headers=headers,
    )

    assert history_response.status_code == 404

    list_response = client.get(
        "/conversations",
        headers=headers,
    )

    assert list_response.status_code == 200
    assert list_response.json()["total_conversations"] == 0


def test_user_cannot_access_another_users_conversation(
    client, fake_graph
):
    user_a_headers = register_and_login(
        client,
        f"user_a_{uuid.uuid4().hex}@example.com",
    )

    user_b_headers = register_and_login(
        client,
        f"user_b_{uuid.uuid4().hex}@example.com",
    )

    thread_id = create_conversation(client, user_a_headers)

    message_response = send_message(
        client,
        user_a_headers,
        thread_id,
    )

    assert message_response.status_code == 200

    response = client.get(
        f"/conversations/{thread_id}",
        headers=user_b_headers,
    )

    assert response.status_code == 404

    response = send_message(
        client,
        user_b_headers,
        thread_id,
    )

    assert response.status_code == 404

    response = client.delete(
        f"/conversations/{thread_id}",
        headers=user_b_headers,
    )

    assert response.status_code == 404

    response = client.get(
        f"/conversations/{thread_id}",
        headers=user_a_headers,
    )

    assert response.status_code == 200


def test_unknown_conversation_returns_404(client, fake_graph):
    headers = register_and_login(
        client,
        f"user_{uuid.uuid4().hex}@example.com",
    )

    unknown_thread_id = uuid.uuid4().hex

    get_response = client.get(
        f"/conversations/{unknown_thread_id}",
        headers=headers,
    )

    assert get_response.status_code == 404

    delete_response = client.delete(
        f"/conversations/{unknown_thread_id}",
        headers=headers,
    )

    assert delete_response.status_code == 404
