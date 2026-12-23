from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routes.upload import router as upload_router
from app.routes.chat import router as chat_router

app = FastAPI(
    title="RAG AI Tutor",
    description="An AI tutor that answers questions from uploaded PDFs.",
    version="1.0.0"
)

# Existing API routes — keep these unchanged
app.include_router(upload_router)
app.include_router(chat_router)


@app.get("/health")
def health():
    return {"status": "healthy"}


# Serve the frontend
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app.mount(
    "/",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend"
)
