import pytest

from app.services.retrieval_service import (
    cosine_similarity,
    retrieve_top_chunks
)


def test_identical_vectors():
    vector = [1.0, 2.0, 3.0]

    result = cosine_similarity(vector, vector)

    assert result == pytest.approx(1.0)


def test_opposite_vectors():
    result = cosine_similarity(
        [1.0, 0.0],
        [-1.0, 0.0]
    )

    assert result == pytest.approx(-1.0)


def test_perpendicular_vectors():
    result = cosine_similarity(
        [1.0, 0.0],
        [0.0, 1.0]
    )

    assert result == pytest.approx(0.0)


def test_zero_vector():
    result = cosine_similarity(
        [0.0, 0.0],
        [1.0, 2.0]
    )

    assert result == 0.0


def test_different_dimensions():
    with pytest.raises(ValueError):
        cosine_similarity(
            [1.0, 2.0],
            [1.0, 2.0, 3.0]
        )


def test_retrieve_top_chunks():
    query_embedding = [1.0, 0.0]

    chunks = [
        {
            "text": "Unrelated information",
            "embedding": [0.0, 1.0]
        },
        {
            "text": "Sound is produced by vibrations",
            "embedding": [0.9, 0.1]
        },
        {
            "text": "Sound travels through a medium",
            "embedding": [0.8, 0.2]
        }
    ]

    results = retrieve_top_chunks(
        query_embedding,
        chunks,
        top_k=2
    )

    assert len(results) == 2
    assert results[0]["text"] == "Sound is produced by vibrations"
    assert results[1]["text"] == "Sound travels through a medium"

    assert results[0]["similarity"] > results[1]["similarity"]


def test_invalid_top_k():
    with pytest.raises(ValueError):
        retrieve_top_chunks(
            [1.0, 0.0],
            [],
            top_k=0
        )
