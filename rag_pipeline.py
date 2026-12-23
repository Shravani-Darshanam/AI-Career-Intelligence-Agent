
from google import genai
from dotenv import load_dotenv
import os

from vector_store import search_documents


# 1. Load Gemini API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


# 2. Generate an answer using retrieved context
def answer_with_context(question: str, n_results: int = 3):

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    # Retrieve relevant document chunks
    retrieved_chunks = search_documents(
        question,
        n_results=n_results
    )

    if not retrieved_chunks:
        return "No relevant information found in the knowledge base."

    # Combine retrieved chunks
    context = "\n\n".join(
        result["text"] for result in retrieved_chunks
    )

    # Build context-aware prompt
    prompt = f"""
You are an AI career assistant.

Answer the user's question using the provided context.

Instructions:
- Use the context as your primary source.
- Do not invent candidate skills or experience.
- Distinguish between existing skills and skills being learned.
- If information is unavailable, clearly say so.
- Give a clear and concise answer.

Context:
{context}

Question:
{question}

Answer:
"""

    # Generate response using Gemini
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


# 3. Test multiple questions
if __name__ == "__main__":

    questions = [
        "Which backend technologies does this candidate know?",
        "Which technologies is this candidate currently learning?",
        "Does this candidate have experience with Kubernetes?"
    ]

    for question in questions:

        print("\n" + "=" * 60)
        print("QUESTION:", question)

        answer = answer_with_context(question)

        print("\nAI RESPONSE:")
        print(answer)

    print("\nRAG TESTING COMPLETED!")
