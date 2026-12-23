
from fastapi import APIRouter, HTTPException

from app.models.schemas import ChatRequest, ChatResponse

from app.services.storage_service import load_chunks
from app.services.embedding_service import generate_query_embedding
from app.services.retrieval_service import retrieve_top_chunks
from app.services.llm_service import generate_answer


router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat_with_pdf(request: ChatRequest):

    # Step 1: Load the uploaded PDF's stored chunks
    try:
        chunks = load_chunks(request.topic_id)

    except (ValueError, FileNotFoundError):
        raise HTTPException(
            status_code=404,
            detail="Uploaded PDF not found. Please upload it again."
        )

    # Step 2: Convert the student's question into an embedding
    try:
        query_embedding = generate_query_embedding(request.question)

    except ConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Embedding service unavailable. Check Ollama."
        )

    # Step 3: Find the four most relevant chunks
    try:
        retrieved_chunks = retrieve_top_chunks(
            query_embedding,
            chunks,
            top_k=4
        )

    except (ValueError, KeyError):
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve relevant document content."
        )

    # Step 4: Generate an answer using the retrieved context
    try:
        answer = generate_answer(
            request.question,
            retrieved_chunks
        )

    except ConnectionError:
        raise HTTPException(
            status_code=503,
            detail="AI model unavailable. Check Ollama."
        )

    # Step 5: Return the answer
    return ChatResponse(
        answer=answer,
        topic_id=request.topic_id
    )
