
import chromadb

from chunking import split_text
from embeddings import generate_embedding


# 1. Connect to persistent ChromaDB
client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="career_documents",
    metadata={"hnsw:space": "cosine"}
)


# 2. Store document chunks and embeddings
def add_documents(chunks: list[str], document_id: str = "resume"):
    if not chunks:
        raise ValueError("No document chunks provided.")

    ids = []
    embeddings = []
    metadatas = []

    for index, chunk in enumerate(chunks):
        if not chunk.strip():
            continue

        ids.append(f"{document_id}_{index}")
        embeddings.append(generate_embedding(chunk))
        metadatas.append({
            "document_id": document_id,
            "chunk_index": index
        })

    if not ids:
        raise ValueError("All document chunks were empty.")

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=[chunk for chunk in chunks if chunk.strip()],
        metadatas=metadatas
    )

    print(f"Successfully stored {len(ids)} chunks.")


# 3. Search for relevant document chunks
def search_documents(question: str, n_results: int = 3):
    if not question or not question.strip():
        raise ValueError("Search question cannot be empty.")

    total_documents = collection.count()

    if total_documents == 0:
        return []

    query_embedding = generate_embedding(question)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, total_documents),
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


# 4. Test the vector database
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

    add_documents(chunks, document_id="sample_resume")

    print("\n--- Searching Document ---")

    question = "Which backend technologies does this candidate know?"

    results = search_documents(question)

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Text:", result["text"])
        print("Distance:", result["distance"])

    print("\nRAG vector storage and retrieval test completed!")
