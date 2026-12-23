
import fitz
import pytest

from app.services.pdf_service import (
    extract_pdf_pages,
    PDFValidationError,
    ScannedPDFError
)

from app.services.chunking_service import chunk_pages


def create_test_pdf(text=None):
    """Create a small PDF in memory for testing."""

    document = fitz.open()
    page = document.new_page()

    if text:
        page.insert_text((50, 50), text)

    pdf_bytes = document.tobytes()
    document.close()

    return pdf_bytes


def test_extract_pdf_text():
    pdf_bytes = create_test_pdf(
        "Sound is produced by vibrating objects."
    )

    pages = extract_pdf_pages(pdf_bytes)

    assert len(pages) == 1
    assert "vibrating objects" in pages[0]["text"]
    assert pages[0]["page_number"] == 1


def test_invalid_pdf():
    with pytest.raises(PDFValidationError):
        extract_pdf_pages(b"This is not a PDF")


def test_empty_pdf_has_no_readable_text():
    pdf_bytes = create_test_pdf()

    with pytest.raises(ScannedPDFError):
        extract_pdf_pages(pdf_bytes)


def test_chunk_size():
    words = " ".join(
        f"word{i}" for i in range(300)
    )

    pages = [{
        "page_number": 1,
        "text": words
    }]

    chunks = chunk_pages(pages)

    assert len(chunks[0]["text"].split()) == 140
    assert len(chunks[1]["text"].split()) == 140


def test_chunk_overlap():
    words = " ".join(
        f"word{i}" for i in range(250)
    )

    pages = [{
        "page_number": 1,
        "text": words
    }]

    chunks = chunk_pages(pages)

    first_chunk = chunks[0]["text"].split()
    second_chunk = chunks[1]["text"].split()

    assert first_chunk[-30:] == second_chunk[:30]


def test_chunk_page_information():
    pages = [
        {
            "page_number": 1,
            "text": " ".join(["sound"] * 100)
        },
        {
            "page_number": 2,
            "text": " ".join(["vibration"] * 100)
        }
    ]

    chunks = chunk_pages(pages)

    assert chunks[0]["start_page"] == 1
    assert chunks[0]["end_page"] == 2

