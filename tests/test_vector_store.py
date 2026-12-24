
import chromadb
import pytest

import vector_store


@pytest.fixture
def isolated_collection(monkeypatch, tmp_path):
    """Create a temporary ChromaDB collection for each test."""

    client = chromadb.PersistentClient(
        path=str(tmp_path / "test_chroma")
    )

    collection = client.get_or_create_collection(
        name="test_career_documents",
        metadata={"hnsw:space": "cosine"}
    )

    monkeypatch.setattr(
        vector_store,
        "collection",
        collection
    )

    def fake_embedding(text):
        # Deterministic 3-dimensional test embedding.
        return [1.0, 0.0, 0.0]

    monkeypatch.setattr(
        vector_store,
        "generate_embedding",
        fake_embedding
    )

    return collection


def test_add_documents_success(isolated_collection):
    count = vector_store.add_documents(
        chunks=["Java developer", "Python developer"],
        document_id="doc-1",
        user_id="user-1"
    )

    assert count == 2
    assert isolated_collection.count() == 2


def test_same_document_id_does_not_overwrite_other_user(
    isolated_collection
):
    vector_store.add_documents(
        chunks=["User A resume"],
        document_id="shared-doc",
        user_id="user-A"
    )

    vector_store.add_documents(
        chunks=["User B resume"],
        document_id="shared-doc",
        user_id="user-B"
    )

    assert isolated_collection.count() == 2

    user_a_records = isolated_collection.get(
        where={
            "$and": [
                {"user_id": "user-A"},
                {"document_id": "shared-doc"}
            ]
        }
    )

    user_b_records = isolated_collection.get(
        where={
            "$and": [
                {"user_id": "user-B"},
                {"document_id": "shared-doc"}
            ]
        }
    )

    assert user_a_records["documents"] == ["User A resume"]
    assert user_b_records["documents"] == ["User B resume"]


def test_reindex_replaces_only_same_users_document(
    isolated_collection
):
    vector_store.add_documents(
        chunks=["Old User A resume"],
        document_id="doc-1",
        user_id="user-A"
    )

    vector_store.add_documents(
        chunks=["User B resume"],
        document_id="doc-1",
        user_id="user-B"
    )

    vector_store.add_documents(
        chunks=["Updated User A resume"],
        document_id="doc-1",
        user_id="user-A"
    )

    assert isolated_collection.count() == 2

    user_a_records = isolated_collection.get(
        where={"user_id": "user-A"}
    )

    user_b_records = isolated_collection.get(
        where={"user_id": "user-B"}
    )

    assert user_a_records["documents"] == [
        "Updated User A resume"
    ]

    assert user_b_records["documents"] == [
        "User B resume"
    ]


def test_search_returns_only_requested_users_document(
    isolated_collection
):
    vector_store.add_documents(
        chunks=["User A knows Java"],
        document_id="shared-doc",
        user_id="user-A"
    )

    vector_store.add_documents(
        chunks=["User B knows Python"],
        document_id="shared-doc",
        user_id="user-B"
    )

    results = vector_store.search_documents(
        question="What programming language?",
        document_id="shared-doc",
        user_id="user-A"
    )

    assert len(results) == 1
    assert results[0]["text"] == "User A knows Java"
    assert results[0]["metadata"]["user_id"] == "user-A"


def test_search_returns_empty_for_unknown_document(
    isolated_collection
):
    results = vector_store.search_documents(
        question="What are the skills?",
        document_id="missing-doc",
        user_id="user-1"
    )

    assert results == []


@pytest.mark.parametrize(
    "chunks, document_id, user_id",
    [
        (["Java"], "doc-1", ""),
        (["Java"], "", "user-1"),
        ([], "doc-1", "user-1"),
        (["", "   "], "doc-1", "user-1"),
    ]
)
def test_add_documents_rejects_invalid_inputs(
    isolated_collection,
    chunks,
    document_id,
    user_id
):
    with pytest.raises(ValueError):
        vector_store.add_documents(
            chunks=chunks,
            document_id=document_id,
            user_id=user_id
        )


@pytest.mark.parametrize(
    "question, document_id, user_id, n_results",
    [
        ("", "doc-1", "user-1", 3),
        ("Java", "", "user-1", 3),
        ("Java", "doc-1", "", 3),
        ("Java", "doc-1", "user-1", 0),
        ("Java", "doc-1", "user-1", -1),
        ("Java", "doc-1", "user-1", 1.5),
        ("Java", "doc-1", "user-1", True),
    ]
)
def test_search_documents_rejects_invalid_inputs(
    isolated_collection,
    question,
    document_id,
    user_id,
    n_results
):
    with pytest.raises(ValueError):
        vector_store.search_documents(
            question=question,
            document_id=document_id,
            user_id=user_id,
            n_results=n_results
        )
