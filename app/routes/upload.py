from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.pdf_service import (
    extract_pdf_pages,
    PDFValidationError,
    ScannedPDFError
)
from app.services.chunking_service import chunk_pages
from app.services.embedding_service import generate_embeddings
from app.services.storage_service import save_chunks


router = APIRouter()


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    # Check filename extension.
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    # Read uploaded file.
    pdf_bytes = await file.read()

    # Check file size.
    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF size cannot exceed 10 MB."
        )

    try:
        # 1. Extract PDF text.
        pages = extract_pdf_pages(pdf_bytes)

        # 2. Create overlapping chunks.
        chunks = chunk_pages(pages)

        # 3. Generate embeddings in batches.
        batch_size = 16
        all_embeddings = []

        for start in range(0, len(chunks), batch_size):
            batch = chunks[start:start + batch_size]

            embeddings = generate_embeddings(
                [chunk["text"] for chunk in batch]
            )

            all_embeddings.extend(embeddings)

        # 4. Attach embeddings to chunks.
        for chunk, embedding in zip(chunks, all_embeddings):
            chunk["embedding"] = embedding

        # 5. Generate unique topic ID.
        topic_id = str(uuid4())

        # 6. Save chunks.
        save_chunks(topic_id, chunks)

        return {
            "message": "PDF uploaded and processed successfully.",
            "topic_id": topic_id,
            "filename": file.filename,
            "total_pages": len(pages),
            "total_chunks": len(chunks)
        }

    except PDFValidationError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except ScannedPDFError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except ConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Embedding service unavailable. Check Ollama."
        )

    finally:
        await file.close()
