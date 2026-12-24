
import os
import uuid

import chromadb
from pathlib import Path

from embeddings import generate_embedding


# Connect to persistent ChromaDB.
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", str(Path(__file__).parent / "chroma_db"))
client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

collection = client.get_or_create_collection(
    name="career_documents",
    metadata={"hnsw:space": "cosine"}
)


def _generate_chunk_id(
    user_id: str,
    document_id: str,
    index: int
) -> str:
    """Generate a deterministic, globally unique chunk ID."""

    unique_key = f"{user_id}:{document_id}:{index}"

    return str(
        uuid.uuid5(uuid.NAMESPACE_URL, unique_key)
    )


def add_documents(
    chunks: list[str],
    document_id: str,
    user_id: str
):
    """Store document chunks belonging to a specific user."""

    if not user_id or not user_id.strip():
        raise ValueError("User ID cannot be empty.")

    if not document_id or not document_id.strip():
        raise ValueError("Document ID cannot be empty.")

    valid_chunks = [
        chunk for chunk in chunks
        if isinstance(chunk, str) and chunk.strip()
    ]

    if not valid_chunks:
        raise ValueError("No valid document chunks provided.")

    ids = []
    embeddings = []
    metadatas = []

    for index, chunk in enumerate(valid_chunks):
        ids.append(
            _generate_chunk_id(user_id, document_id, index)
        )

        embeddings.append(generate_embedding(chunk))

        metadatas.append({
            "user_id": user_id,
            "document_id": document_id,
            "chunk_index": index
        })

    # Replace only this user's previous chunks for this document.
    collection.delete(
        where={
            "$and": [
                {"user_id": user_id},
                {"document_id": document_id}
            ]
        }
    )

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=valid_chunks,
        metadatas=metadatas
    )

    return len(ids)


def get_document_text(
    document_id: str,
    user_id: str
) -> str:
    """Retrieve all chunks of a user's document in original order."""

    if not user_id or not user_id.strip():
        raise ValueError("User ID cannot be empty.")

    if not document_id or not document_id.strip():
        raise ValueError("Document ID cannot be empty.")

    records = collection.get(
        where={
            "$and": [
                {"user_id": user_id},
                {"document_id": document_id}
            ]
        },
        include=["documents", "metadatas"]
    )

    documents = records.get("documents") or []
    metadatas = records.get("metadatas") or []

    if not documents:
        return ""

    ordered_chunks = sorted(
        zip(documents, metadatas),
        key=lambda item: item[1].get("chunk_index", 0)
    )

    return "\n\n".join(
        document.strip()
        for document, _ in ordered_chunks
        if document and document.strip()
    )


def search_documents(
    question: str,
    document_id: str,
    user_id: str,
    n_results: int = 3
):
    """Retrieve relevant chunks belonging to a specific user and document."""

    if not question or not question.strip():
        raise ValueError("Search question cannot be empty.")

    if not user_id or not user_id.strip():
        raise ValueError("User ID cannot be empty.")

    if not document_id or not document_id.strip():
        raise ValueError("Document ID cannot be empty.")

    if (
        not isinstance(n_results, int)
        or isinstance(n_results, bool)
        or n_results < 1
    ):
        raise ValueError("n_results must be a positive integer.")

    ownership_filter = {
        "$and": [
            {"user_id": user_id},
            {"document_id": document_id}
        ]
    }

    matching_records = collection.get(
        where=ownership_filter
    )

    matching_count = len(matching_records["ids"])

    if matching_count == 0:
        return []

    query_embedding = generate_embedding(question)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, matching_count),
        where=ownership_filter,
        include=["documents", "metadatas", "distances"]
    )

    retrieved_documents = []

    for index, document in enumerate(results["documents"][0]):
        retrieved_documents.append({
            "text": document,
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return retrieved_documents
