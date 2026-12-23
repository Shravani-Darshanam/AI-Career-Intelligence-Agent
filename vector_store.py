
import chromadb

from chunking import split_text
from embeddings import generate_embedding


# Connect to persistent ChromaDB
client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="career_documents",
    metadata={"hnsw:space": "cosine"}
)


def add_documents(chunks: list[str], document_id: str):
    """Store chunks belonging to one specific document."""

    if not document_id or not document_id.strip():
        raise ValueError("Document ID cannot be empty.")

    valid_chunks = [
        chunk for chunk in chunks if chunk and chunk.strip()
    ]

    if not valid_chunks:
        raise ValueError("No valid document chunks provided.")

    ids = []
    embeddings = []
    metadatas = []

    for index, chunk in enumerate(valid_chunks):
        ids.append(f"{document_id}_{index}")
        embeddings.append(generate_embedding(chunk))
        metadatas.append({
            "document_id": document_id,
            "chunk_index": index
        })

    # Replace previous chunks if this document is indexed again.
    collection.delete(
        where={"document_id": document_id}
    )

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=valid_chunks,
        metadatas=metadatas
    )

    return len(ids)


def search_documents(
    question: str,
    document_id: str,
    n_results: int = 3
):
    """Retrieve relevant chunks from one specific document."""

    if not question or not question.strip():
        raise ValueError("Search question cannot be empty.")

    if not document_id or not document_id.strip():
        raise ValueError("Document ID cannot be empty.")

    if n_results < 1:
        raise ValueError("n_results must be at least 1.")

    # Count only chunks belonging to this document.
    matching_records = collection.get(
        where={"document_id": document_id}
    )

    matching_count = len(matching_records["ids"])

    if matching_count == 0:
        return []

    query_embedding = generate_embedding(question)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, matching_count),
        where={"document_id": document_id},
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


if __name__ == "__main__":

    sample_resume = """
    I am a software developer.
    I know Java, Spring Boot and MySQL.
    I have experience building REST APIs.
    I am learning Python and Generative AI.
    I have knowledge of Data Structures and Algorithms.
    """

    print("\n--- Splitting Document ---")

    chunks = split_text(sample_resume)

    print("Total chunks:", len(chunks))

    print("\n--- Storing Document ---")

    count = add_documents(
        chunks,
        document_id="sample_resume"
    )

    print("Stored chunks:", count)

    print("\n--- Searching Document ---")

    question = "Which backend technologies does this candidate know?"

    results = search_documents(
        question,
        document_id="sample_resume"
    )

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Text:", result["text"])
        print("Distance:", result["distance"])

    print("\nVector storage and retrieval test completed!")
