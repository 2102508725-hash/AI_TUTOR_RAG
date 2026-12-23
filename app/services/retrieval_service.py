import math


def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float]
) -> float:
    """
    Calculate cosine similarity between two vectors.

    Returns a value between -1 and 1.
    Higher values mean greater similarity.
    """

    if len(vector_a) != len(vector_b):
        raise ValueError("Vectors must have the same dimensions.")

    if not vector_a:
        raise ValueError("Vectors cannot be empty.")

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def retrieve_top_chunks(
    query_embedding: list[float],
    chunks: list[dict],
    top_k: int = 4
) -> list[dict]:
    """
    Find the most relevant document chunks for a question.

    Each chunk must contain:
    - text
    - embedding
    """

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    scored_chunks = []

    for chunk in chunks:

        similarity = cosine_similarity(
            query_embedding,
            chunk["embedding"]
        )

        # Copy the chunk so the original is not modified.
        result = chunk.copy()
        result["similarity"] = similarity

        scored_chunks.append(result)

    # Sort from highest similarity to lowest.
    scored_chunks.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return scored_chunks[:top_k]
