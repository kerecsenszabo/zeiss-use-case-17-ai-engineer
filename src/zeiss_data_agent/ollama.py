"""Limit local Ollama model memory to the lifetime of a pipeline run."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

import httpx

from .config import settings

# Ollama loads a model for the request and releases it when the response completes.
KEEP_ALIVE_SECONDS = 0


def unload_model(model: str) -> None:
    """Best-effort unload so a failed request cannot pin model memory."""
    try:
        response = httpx.post(
            f"{settings.ollama_base_url}/api/generate",
            json={
                "model": model,
                "prompt": "",
                "stream": False,
                "keep_alive": KEEP_ALIVE_SECONDS,
            },
            timeout=5,
        )
        response.raise_for_status()
    except httpx.HTTPError:
        pass


def unload_models() -> None:
    """Unload every model used by the data-agent pipeline."""
    for model in dict.fromkeys((settings.embedding_model, settings.generation_model)):
        unload_model(model)


@contextmanager
def contained_models() -> Iterator[None]:
    """Contain Ollama model memory to one pipeline execution."""
    try:
        yield
    finally:
        unload_models()
