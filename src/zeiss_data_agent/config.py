"""Runtime configuration for the local Data Agent."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    root: Path = field(default_factory=lambda: PROJECT_ROOT)
    ollama_base_url: str = field(
        default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    )
    generation_model: str = field(
        default_factory=lambda: os.getenv("OLLAMA_MODEL", "granite4.1:3b")
    )
    embedding_model: str = field(
        default_factory=lambda: os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    )
    use_llm: bool = field(
        default_factory=lambda: os.getenv("USE_LLM", "true").lower()
        not in {"0", "false", "no"}
    )
    max_tool_steps: int = field(
        default_factory=lambda: int(os.getenv("MAX_TOOL_STEPS", "4"))
    )
    max_rows: int = field(
        default_factory=lambda: int(os.getenv("MAX_QUERY_ROWS", "100"))
    )

    @property
    def duckdb_path(self) -> Path:
        return self.root / "data" / "duckdb" / "manufacturing.duckdb"

    @property
    def rag_path(self) -> Path:
        return self.root / "data" / "rag" / "knowledge.sqlite3"

    @property
    def trace_path(self) -> Path:
        return self.root / "data" / "rag" / "traces.sqlite3"

    @property
    def manifest_path(self) -> Path:
        return self.root / "data" / "manifest.json"


settings = Settings()
