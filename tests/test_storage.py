import pytest

from app.services import storage_service


def test_save_and_load_chunks(tmp_path, monkeypatch):

    monkeypatch.setattr(
        storage_service,
        "VECTOR_DIR",
        tmp_path
    )

    topic_id = "12345678-1234-5678-1234-567812345678"

    chunks = [
        {
            "chunk_index": 0,
            "text": "Sound is produced by vibrations.",
            "start_page": 1,
            "end_page": 1,
            "embedding": [0.1, 0.2, 0.3]
        }
    ]

    storage_service.save_chunks(topic_id, chunks)

    loaded_chunks = storage_service.load_chunks(topic_id)

    assert loaded_chunks == chunks


def test_missing_topic():

    topic_id = "12345678-1234-5678-1234-567812345678"

    with pytest.raises(FileNotFoundError):
        storage_service.load_chunks(topic_id)


def test_invalid_topic_id():

    with pytest.raises(ValueError):
        storage_service.save_chunks(
            "../invalid",
            []
        )


def test_multiple_topics(tmp_path, monkeypatch):

    monkeypatch.setattr(
        storage_service,
        "VECTOR_DIR",
        tmp_path
    )

    topic_a = "12345678-1234-5678-1234-567812345678"
    topic_b = "87654321-4321-8765-4321-876543218765"

    chunks_a = [{"text": "Sound"}]
    chunks_b = [{"text": "Light"}]

    storage_service.save_chunks(topic_a, chunks_a)
    storage_service.save_chunks(topic_b, chunks_b)

    assert storage_service.load_chunks(topic_a) == chunks_a
    assert storage_service.load_chunks(topic_b) == chunks_b
