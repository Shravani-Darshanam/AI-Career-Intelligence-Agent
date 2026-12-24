
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_text(text: str) -> list[str]:
    """
    Split a long document into smaller overlapping chunks.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Input text must be a non-empty string.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = splitter.split_text(text)

    return chunks


if __name__ == "__main__":

    sample_resume = """
    Candidate Skills:
    Java, Python, MySQL, Spring Boot, REST APIs and Git.

    Projects:
    Developed a Student Management System using Spring Boot.
    Implemented CRUD operations and integrated MySQL.

    Experience:
    Worked on backend development and database integration.
    Created REST APIs for managing student records.

    Education:
    Bachelor of Technology in Electronics and Communication Engineering.

    Career Goal:
    Seeking a Java Backend Developer position.

    Technical Interests:
    Interested in AI, Machine Learning, RAG systems and Agentic AI.
    Learning LangChain, vector databases and LLM integration.

    Additional Projects:
    Built a Product Review Sentiment Analysis project using Python.
    Used TF-IDF and Machine Learning algorithms for text classification.

    Technical Learning:
    Currently learning Retrieval-Augmented Generation.
    Exploring document processing, text embeddings and semantic search.
    Interested in building AI-powered career guidance applications.

    Backend Development:
    Building REST APIs using FastAPI.
    Learning Python application development and Gemini API integration.
    Exploring database management, API validation and error handling.

    Future Goals:
    Become an AI and Backend Developer.
    Build intelligent applications that help students identify career opportunities.
    """

    result = split_text(sample_resume)

    print("=" * 50)
    print("RAG TEXT CHUNKING RESULTS")
    print("=" * 50)

    print("\nTotal chunks:", len(result))

    for index, chunk in enumerate(result, start=1):
        print(f"\n--- Chunk {index} ---")
        print(chunk)
        print("Characters:", len(chunk))

    print("\n" + "=" * 50)
    print("CHUNKING COMPLETED SUCCESSFULLY")
    print("=" * 50)
