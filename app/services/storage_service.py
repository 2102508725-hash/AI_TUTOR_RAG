import json
from pathlib import Path
from uuid import UUID


# Location where vector data will be stored.
VECTOR_DIR = Path("data/vectors")


def validate_topic_id(topic_id: str) -> str:
    """Ensure topic ID is a valid UUID."""

    try:
        return str(UUID(topic_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Invalid topic ID.")


def save_chunks(
    topic_id: str,
    chunks: list[dict]
) -> None:
    """
    Save chunks and their embeddings to a JSON file.
    """

    topic_id = validate_topic_id(topic_id)

    VECTOR_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = VECTOR_DIR / f"{topic_id}.json"
    temporary_path = VECTOR_DIR / f"{topic_id}.tmp"

    # Write first to a temporary file to avoid partial JSON files.
    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(chunks, file, ensure_ascii=False)

    temporary_path.replace(file_path)


def load_chunks(topic_id: str) -> list[dict]:
    """
    Load previously saved chunks from JSON.
    """

    topic_id = validate_topic_id(topic_id)

    file_path = VECTOR_DIR / f"{topic_id}.json"

    if not file_path.exists():
        raise FileNotFoundError("Uploaded topic was not found.")

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)
