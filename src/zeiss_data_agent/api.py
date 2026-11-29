"""FastAPI application for the local Data Agent."""

from __future__ import annotations

from fastapi import FastAPI

from .agent import ask
from .config import settings
from .models import AskRequest, AskResponse

app = FastAPI(
    title="Zeiss Semiconductor Data Agent",
    version="0.1.0",
    description="Traceable LLM RAG over semiconductor equipment data and domain knowledge.",
)

@app.get("/health")
def health() -> dict[str, str | bool]:
    return {
        "status": "ok",
        "database_ready": settings.duckdb_path.exists(),
        "rag_index_ready": settings.rag_path.exists(),
        "generation_model": settings.generation_model,
        "embedding_model": settings.embedding_model,
    }


@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest) -> AskResponse:
    return ask(request.question, request.conversation_id)
