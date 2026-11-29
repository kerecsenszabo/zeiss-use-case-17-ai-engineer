"""Local vector retrieval through Ollama embeddings and SQLite."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

import httpx
import numpy as np

from .config import settings
from .ollama import KEEP_ALIVE_SECONDS


def _embed_query(question: str) -> np.ndarray:
    response = httpx.post(
        f"{settings.ollama_base_url}/api/embed",
        json={
            "model": settings.embedding_model,
            "input": [question],
            "keep_alive": KEEP_ALIVE_SECONDS,
        },
        timeout=60,
    )
    response.raise_for_status()
    vector = np.asarray(response.json()["embeddings"][0], dtype=np.float32)
    vector /= max(float(np.linalg.norm(vector)), 1e-12)
    return vector


def retrieve(question: str, top_k: int = 4) -> list[dict[str, Any]]:
    if not settings.rag_path.exists():
        raise FileNotFoundError(
            f"RAG index missing at {settings.rag_path}. Run scripts/build_knowledge_index.py."
        )

    query_vector = _embed_query(question)
    connection = sqlite3.connect(settings.rag_path)
    try:
        rows = connection.execute(
            "SELECT chunk_id, source, heading, content, embedding, embedding_model FROM chunks"
        ).fetchall()
    finally:
        connection.close()

    ranked = []
    for chunk_id, source, heading, content, embedding, model in rows:
        vector = np.frombuffer(embedding, dtype=np.float32)
        score = float(np.dot(query_vector, vector))
        ranked.append(
            {
                "chunk_id": chunk_id,
                "source": source,
                "heading": heading,
                "content": content,
                "score": score,
                "embedding_model": model,
            }
        )
    ranked.sort(key=lambda item: item["score"], reverse=True)
    return ranked[:top_k]


def knowledge_path(source: str) -> Path:
    return settings.root / source
