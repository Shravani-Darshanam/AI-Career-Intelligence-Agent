
import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# Initialize Gemini client
client = genai.Client(api_key=api_key)


def generate_embedding(text: str):
    """Convert text into a numerical embedding vector."""

    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    response = client.models.embed_content(
        model="gemini-embedding-2",
        contents=f"title: none | text: {text}"
    )

    if not response.embeddings:
        raise RuntimeError("Gemini returned no embeddings.")

    return response.embeddings[0].values


if __name__ == "__main__":

    sample_text = "I know Java, Spring Boot and MySQL."

    embedding = generate_embedding(sample_text)

    print("=" * 50)
    print("GEMINI EMBEDDING RESULTS")
    print("=" * 50)

    print("\nOriginal text:", sample_text)
    print("\nEmbedding dimensions:", len(embedding))
    print("\nFirst 10 vector values:", embedding[:10])

    print("\nEmbedding generated successfully!")
