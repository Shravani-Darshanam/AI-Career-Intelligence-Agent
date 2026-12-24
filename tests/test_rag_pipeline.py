
import pytest

import rag_pipeline


@pytest.fixture
def mock_retrieval(monkeypatch):
    def fake_search(**kwargs):
        return [
            {
                "text": "Candidate knows Java and Python.",
                "metadata": {
                    "user_id": "user-1",
                    "document_id": "resume-1"
                },
                "distance": 0.2
            },
            {
                "text": "Candidate has experience with SQL.",
                "metadata": {
                    "user_id": "user-1",
                    "document_id": "resume-1"
                },
                "distance": 0.3
            }
        ]

    monkeypatch.setattr(
        rag_pipeline,
        "search_documents",
        fake_search
    )


def test_answer_with_context_success(
    monkeypatch,
    mock_retrieval
):
    captured = {}

    class FakeResponse:
        text = "The candidate knows Java, Python and SQL."

    class FakeModels:
        def generate_content(self, **kwargs):
            captured.update(kwargs)
            return FakeResponse()

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(
        rag_pipeline,
        "client",
        FakeClient()
    )

    result = rag_pipeline.answer_with_context(
        question="Which programming languages does the candidate know?",
        document_id="resume-1",
        user_id="user-1"
    )

    assert "Java" in result
    assert captured["model"] == "gemini-3.5-flash-lite"
    assert "Candidate knows Java and Python." in captured["contents"]
    assert "Candidate has experience with SQL." in captured["contents"]


def test_answer_with_context_returns_message_when_no_chunks(
    monkeypatch
):
    monkeypatch.setattr(
        rag_pipeline,
        "search_documents",
        lambda **kwargs: []
    )

    result = rag_pipeline.answer_with_context(
        question="What skills does the candidate have?",
        document_id="resume-1",
        user_id="user-1"
    )

    assert result == "No relevant information found in this document."


@pytest.mark.parametrize(
    "question, document_id, user_id",
    [
        ("", "resume-1", "user-1"),
        ("   ", "resume-1", "user-1"),
        ("What skills?", "", "user-1"),
        ("What skills?", "   ", "user-1"),
        ("What skills?", "resume-1", ""),
        ("What skills?", "resume-1", "   "),
    ]
)
def test_answer_with_context_rejects_empty_inputs(
    question,
    document_id,
    user_id
):
    with pytest.raises(ValueError):
        rag_pipeline.answer_with_context(
            question=question,
            document_id=document_id,
            user_id=user_id
        )


@pytest.mark.parametrize(
    "question, document_id, user_id",
    [
        (123, "resume-1", "user-1"),
        ("What skills?", 123, "user-1"),
        ("What skills?", "resume-1", 123),
    ]
)
def test_answer_with_context_rejects_non_string_inputs(
    question,
    document_id,
    user_id
):
    with pytest.raises(ValueError):
        rag_pipeline.answer_with_context(
            question=question,
            document_id=document_id,
            user_id=user_id
        )


def test_answer_with_context_empty_gemini_response(
    monkeypatch,
    mock_retrieval
):
    class FakeResponse:
        text = None

    class FakeModels:
        def generate_content(self, **kwargs):
            return FakeResponse()

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(
        rag_pipeline,
        "client",
        FakeClient()
    )

    with pytest.raises(RuntimeError, match="empty response"):
        rag_pipeline.answer_with_context(
            question="What skills?",
            document_id="resume-1",
            user_id="user-1"
        )


def test_answer_with_context_propagates_gemini_failure(
    monkeypatch,
    mock_retrieval
):
    class FakeModels:
        def generate_content(self, **kwargs):
            raise RuntimeError("Gemini service unavailable")

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(
        rag_pipeline,
        "client",
        FakeClient()
    )

    with pytest.raises(
        RuntimeError,
        match="Gemini service unavailable"
    ):
        rag_pipeline.answer_with_context(
            question="What skills?",
            document_id="resume-1",
            user_id="user-1"
        )
