import requests


OLLAMA_URL = "http://localhost:11434/api/embed"
EMBEDDING_MODEL = "nomic-embed-text"


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Convert a list of text chunks into numerical embeddings.
    """

    if not texts:
        return []

    # Add the document prefix required by Nomic.
    formatted_texts = [
        f"search_document: {text}"
        for text in texts
    ]

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": EMBEDDING_MODEL,
                "input": formatted_texts
            },
            timeout=60
        )

        response.raise_for_status()

        data = response.json()

        embeddings = data["embeddings"]

        if len(embeddings) != len(texts):
            raise ValueError("Embedding count does not match input count.")

        return embeddings

    except requests.exceptions.RequestException as error:
        raise ConnectionError(
            "Could not connect to Ollama. Make sure Ollama is running."
        ) from error


def generate_query_embedding(question: str) -> list[float]:
    """
    Generate an embedding for a user's question.
    """

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    formatted_question = f"search_query: {question}"

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": EMBEDDING_MODEL,
                "input": formatted_question
            },
            timeout=60
        )

        response.raise_for_status()

        return response.json()["embeddings"][0]

    except requests.exceptions.RequestException as error:
        raise ConnectionError(
            "Could not connect to Ollama. Make sure Ollama is running."
        ) from error
