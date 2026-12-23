from app.services.embedding_service import (
    generate_embeddings,
    generate_query_embedding
)


def test_document_embeddings():
    texts = [
        "Sound is produced by vibrating objects.",
        "Sound travels through a medium."
    ]

    embeddings = generate_embeddings(texts)

    assert len(embeddings) == 2
    assert len(embeddings[0]) > 0
    assert len(embeddings[1]) > 0


def test_query_embedding():
    question = "How is sound produced?"

    embedding = generate_query_embedding(question)

    assert len(embedding) > 0
    assert all(isinstance(value, (int, float)) for value in embedding)


def test_empty_document_list():
    assert generate_embeddings([]) == []
