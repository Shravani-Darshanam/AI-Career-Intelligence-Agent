import pytest

import embeddings


def test_generate_embedding_success(monkeypatch):
    class FakeEmbedding:
        values = [0.1, 0.2, 0.3]

    class FakeResponse:
        embeddings = [FakeEmbedding()]

    def fake_embed_content(**kwargs):
        assert kwargs["model"] == "gemini-embedding-2"
        assert kwargs["contents"] == "title: none | text: Java"
        return FakeResponse()

    monkeypatch.setattr(
        embeddings.client.models,
        "embed_content",
        fake_embed_content
    )

    result = embeddings.generate_embedding("Java")

    assert result == [0.1, 0.2, 0.3]


@pytest.mark.parametrize("invalid_text", [
    "",
    "   ",
    "\n",
    None,
    123,
    [],
])
def test_generate_embedding_rejects_invalid_input(invalid_text):
    with pytest.raises(ValueError):
        embeddings.generate_embedding(invalid_text)


def test_generate_embedding_rejects_missing_embeddings(monkeypatch):
    class FakeResponse:
        embeddings = []

    def fake_embed_content(**kwargs):
        return FakeResponse()

    monkeypatch.setattr(
        embeddings.client.models,
        "embed_content",
        fake_embed_content
    )

    with pytest.raises(RuntimeError, match="no embeddings"):
        embeddings.generate_embedding("Java")


def test_generate_embedding_rejects_missing_values(monkeypatch):
    class FakeEmbedding:
        values = None

    class FakeResponse:
        embeddings = [FakeEmbedding()]

    def fake_embed_content(**kwargs):
        return FakeResponse()

    monkeypatch.setattr(
        embeddings.client.models,
        "embed_content",
        fake_embed_content
    )

    with pytest.raises(RuntimeError, match="no usable values"):
        embeddings.generate_embedding("Java")


def test_generate_embedding_propagates_api_error(monkeypatch):
    def fake_embed_content(**kwargs):
        raise RuntimeError("Gemini API unavailable")

    monkeypatch.setattr(
        embeddings.client.models,
        "embed_content",
        fake_embed_content
    )

    with pytest.raises(RuntimeError, match="Gemini API unavailable"):
        embeddings.generate_embedding("Java")