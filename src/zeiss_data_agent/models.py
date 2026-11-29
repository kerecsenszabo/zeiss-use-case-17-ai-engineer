"""Request and evidence models."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    conversation_id: str = Field(default="demo", max_length=200)


class Evidence(BaseModel):
    type: Literal["dataset", "knowledge"]
    source: str | None = None
    source_files: list[str] = Field(default_factory=list)
    chunk_id: str | None = None
    heading: str | None = None
    score: float | None = None
    dataset: str | None = None
    sql: str | None = None
    row_count: int | None = None
    doi: str | None = None
    licence: str | None = None
    rows: list[dict[str, Any]] = Field(default_factory=list)


class Trace(BaseModel):
    request_id: str
    model: str
    embedding_model: str
    llm_used: bool
    fallback_used: bool
    intent: str
    tool_calls: int
    retrieved_chunks: list[str]
    max_tool_steps: int
    latency_ms: int


class AskResponse(BaseModel):
    request_id: str
    status: Literal["answered", "insufficient_evidence"]
    answer: str
    evidence: list[Evidence]
    limitations: list[str]
    trace: Trace
