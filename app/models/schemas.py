from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    message: str
    topic_id: str
    filename: str
    total_pages: int
    total_chunks: int


class ChatRequest(BaseModel):
    topic_id: str
    question: str = Field(
        min_length=1,
        max_length=1000
    )


class ChatResponse(BaseModel):
    answer: str
    topic_id: str
