import pytest

from unittest.mock import patch, Mock

from app.services.llm_service import generate_answer


def test_no_context_returns_refusal():
    answer = generate_answer(
        "What is sound?",
        []
    )

    assert answer == (
        "I couldn't find this information in the uploaded chapter."
    )


def test_empty_question():
    with pytest.raises(ValueError):
        generate_answer("   ", [])


@patch("app.services.llm_service.requests.post")
def test_generate_answer(mock_post):

    mock_response = Mock()

    mock_response.json.return_value = {
        "message": {
            "content": "Sound is produced by vibrating objects."
        }
    }

    mock_post.return_value = mock_response

    chunks = [
        {
            "text": "Sound is produced by vibrating objects.",
            "start_page": 2,
            "end_page": 2
        }
    ]

    answer = generate_answer(
        "How is sound produced?",
        chunks
    )

    assert answer == "Sound is produced by vibrating objects."

    mock_post.assert_called_once()


@patch("app.services.llm_service.requests.post")
def test_context_is_sent_to_ollama(mock_post):

    mock_response = Mock()

    mock_response.json.return_value = {
        "message": {
            "content": "Sound is produced by vibrations."
        }
    }

    mock_post.return_value = mock_response

    chunks = [
        {
            "text": "Sound is produced by vibrations.",
            "start_page": 1,
            "end_page": 1
        }
    ]

    generate_answer(
        "How is sound produced?",
        chunks
    )

    sent_data = mock_post.call_args.kwargs["json"]

    assert sent_data["model"] == "llama3.2:3b"

    assert "Sound is produced by vibrations." in (
        sent_data["messages"][1]["content"]
    )

    assert sent_data["stream"] is False
