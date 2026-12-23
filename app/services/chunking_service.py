
def chunk_pages(
    pages: list[dict],
    chunk_size: int = 140,
    overlap: int = 30
) -> list[dict]:
    """
    Divide extracted PDF pages into overlapping word chunks.

    Each chunk keeps its original PDF page information.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    # Store every word along with its original page number.
    words_with_pages = []

    for page in pages:
        words = page["text"].split()

        for word in words:
            words_with_pages.append({
                "word": word,
                "page_number": page["page_number"]
            })

    chunks = []

    # Move forward by chunk_size - overlap words.
    step = chunk_size - overlap

    for start in range(0, len(words_with_pages), step):

        end = min(start + chunk_size, len(words_with_pages))

        selected_words = words_with_pages[start:end]

        # Stop if there are no words.
        if not selected_words:
            break

        chunk_text = " ".join(
            item["word"] for item in selected_words
        )

        page_numbers = [
            item["page_number"] for item in selected_words
        ]

        chunks.append({
            "chunk_index": len(chunks),
            "text": chunk_text,
            "start_page": min(page_numbers),
            "end_page": max(page_numbers)
        })

        # No more words remain.
        if end == len(words_with_pages):
            break

    return chunks

