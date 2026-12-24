
from google import genai

from config import GEMINI_API_KEY


# Initialize Gemini client using centralized configuration.
client = genai.Client(api_key=GEMINI_API_KEY)


def generate_embedding(text: str) -> list[float]:
    """Convert text into a numerical embedding vector."""

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Input text must be a non-empty string.")

    response = client.models.embed_content(
        model="gemini-embedding-2",
        contents=f"title: none | text: {text}"
    )

    if not response.embeddings:
        raise RuntimeError("Gemini returned no embeddings.")

    values = response.embeddings[0].values

    if values is None or len(values) == 0:
        raise RuntimeError("Gemini returned no usable values.")

    return values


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
