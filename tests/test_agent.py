
from types import SimpleNamespace

import pytest
import agent
from langchain_core.messages import HumanMessage, AIMessage


def test_classify_intent_valid_category(monkeypatch):
    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: SimpleNamespace(
                text="resume"
            )
        )
    )
    monkeypatch.setattr(agent, "client", fake_client)

    result = agent.classify_intent({
        "question": "Review my resume",
        "messages": [HumanMessage(content="Review my resume")]
    })

    assert result["intent"] == "resume"


def test_classify_intent_invalid_category_defaults_to_general(monkeypatch):
    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: SimpleNamespace(
                text="unknown"
            )
        )
    )
    monkeypatch.setattr(agent, "client", fake_client)

    result = agent.classify_intent({
        "question": "Hello",
        "messages": [HumanMessage(content="Hello")]
    })

    assert result["intent"] == "general"


def test_classify_intent_empty_response_raises_error(monkeypatch):
    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: SimpleNamespace(text="")
        )
    )
    monkeypatch.setattr(agent, "client", fake_client)

    with pytest.raises(RuntimeError):
        agent.classify_intent({
            "question": "Hello",
            "messages": [HumanMessage(content="Hello")]
        })


@pytest.mark.parametrize(
    "intent, expected",
    [
        ("resume", "resume_assistant"),
        ("job_analysis", "job_assistant"),
        ("skill_gap", "skill_gap_assistant"),
        ("general", "career_assistant"),
        ("unknown", "career_assistant"),
    ],
)
def test_route_by_intent(intent, expected):
    assert agent.route_by_intent({"intent": intent}) == expected


def test_resume_assistant_requires_ids():
    result = agent.resume_assistant({
        "question": "Review my resume",
        "user_id": "",
        "document_id": ""
    })

    assert "valid user ID" in result["response"]


def test_resume_assistant_calls_rag(monkeypatch):
    monkeypatch.setattr(
        agent,
        "answer_with_context",
        lambda **kwargs: "Resume analysis result"
    )

    result = agent.resume_assistant({
        "question": "What are my skills?",
        "user_id": "user-1",
        "document_id": "doc-1"
    })

    assert result["response"] == "Resume analysis result"
    assert isinstance(result["messages"][0], AIMessage)


def test_job_assistant_requires_description():
    result = agent.job_assistant({"job_description": ""})

    assert result["response"] == "Please provide a job description."


def test_job_assistant_calls_service(monkeypatch):
    monkeypatch.setattr(
        agent,
        "analyze_job_description",
        lambda description: "Job analysis result"
    )

    result = agent.job_assistant({
        "job_description": "Java developer required"
    })

    assert result["response"] == "Job analysis result"


def test_skill_gap_assistant_requires_resume():
    result = agent.skill_gap_assistant({
        "resume_text": "",
        "job_description": "Java developer"
    })

    assert result["response"] == "Please provide resume text."


def test_skill_gap_assistant_calls_service(monkeypatch):
    monkeypatch.setattr(
        agent,
        "analyze_skill_gap",
        lambda **kwargs: "Skill gap result"
    )

    result = agent.skill_gap_assistant({
        "resume_text": "Java and SQL",
        "job_description": "Java developer"
    })

    assert result["response"] == "Skill gap result"


def test_career_assistant_returns_response(monkeypatch):
    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: SimpleNamespace(
                text="Learn Spring Boot next."
            )
        )
    )
    monkeypatch.setattr(agent, "client", fake_client)

    result = agent.career_assistant({
        "question": "What should I learn?",
        "messages": [HumanMessage(content="What should I learn?")]
    })

    assert result["response"] == "Learn Spring Boot next."
    assert isinstance(result["messages"][0], AIMessage)


def test_career_assistant_empty_response_raises_error(monkeypatch):
    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: SimpleNamespace(text=None)
        )
    )
    monkeypatch.setattr(agent, "client", fake_client)

    with pytest.raises(RuntimeError):
        agent.career_assistant({
            "question": "Hello",
            "messages": [HumanMessage(content="Hello")]
        })


def test_classify_intent_limits_history_to_latest_10_messages(monkeypatch):
    captured = {}

    def fake_generate_content(**kwargs):
        captured["prompt"] = kwargs["contents"]
        return SimpleNamespace(text="general")

    monkeypatch.setattr(
        agent,
        "client",
        SimpleNamespace(
            models=SimpleNamespace(generate_content=fake_generate_content)
        )
    )

    messages = [
        HumanMessage(content=f"PREVIOUS_{i:02d}")
        for i in range(12)
    ]
    messages.append(HumanMessage(content="LATEST_QUESTION"))

    agent.classify_intent({
        "question": "LATEST_QUESTION",
        "messages": messages
    })

    prompt = captured["prompt"]

    assert "PREVIOUS_00" not in prompt
    assert "PREVIOUS_01" not in prompt
    assert "PREVIOUS_02" in prompt
    assert "PREVIOUS_11" in prompt
    assert "LATEST_QUESTION" in prompt


def test_career_assistant_limits_history_to_latest_10_messages(monkeypatch):
    captured = {}

    def fake_generate_content(**kwargs):
        captured["prompt"] = kwargs["contents"]
        return SimpleNamespace(text="Career guidance")

    monkeypatch.setattr(
        agent,
        "client",
        SimpleNamespace(
            models=SimpleNamespace(generate_content=fake_generate_content)
        )
    )

    messages = [
        HumanMessage(content=f"PREVIOUS_{i:02d}")
        for i in range(12)
    ]
    messages.append(HumanMessage(content="LATEST_QUESTION"))

    agent.career_assistant({
        "question": "LATEST_QUESTION",
        "messages": messages
    })

    prompt = captured["prompt"]

    assert "PREVIOUS_00" not in prompt
    assert "PREVIOUS_01" not in prompt
    assert "PREVIOUS_02" in prompt
    assert "PREVIOUS_11" in prompt
    assert "LATEST_QUESTION" in prompt
