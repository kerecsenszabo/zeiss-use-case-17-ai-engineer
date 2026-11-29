#!/usr/bin/env python3
"""Chunk the local knowledge records and build the SQLite RAG index."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
from pathlib import Path

import httpx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_DIR = ROOT / "knowledge"
TARGET = ROOT / "data" / "rag" / "knowledge.sqlite3"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def chunks_for_document(path: Path) -> list[dict[str, str]]:
    text = path.read_text().strip()
    title_match = re.search(r"^#\s+(.+)$", text, flags=re.MULTILINE)
    title = title_match.group(1).strip() if title_match else path.stem

    parts = re.split(r"(?m)^##\s+", text)
    intro = parts[0]
    body = intro.split("\n", 1)[1].strip() if "\n" in intro else ""
    chunks: list[dict[str, str]] = []
    if body:
        chunks.append({"heading": "Overview", "content": f"# {title}\n\n{body}"})

    for part in parts[1:]:
        heading, _, content = part.partition("\n")
        content = content.strip()
        if content:
            chunks.append(
                {
                    "heading": heading.strip(),
                    "content": f"# {title}\n\n## {heading.strip()}\n\n{content}",
                }
            )

    records = []
    for chunk in chunks:
        chunk_id = f"{path.stem}#{slug(chunk['heading'])}"
        records.append(
            {
                "chunk_id": chunk_id,
                "source": str(path.relative_to(ROOT)),
                "heading": chunk["heading"],
                "content": chunk["content"],
            }
        )
    return records


def embed(texts: list[str]) -> list[list[float]]:
    response = httpx.post(
        f"{OLLAMA_BASE_URL}/api/embed",
        json={"model": EMBED_MODEL, "input": texts, "keep_alive": 0},
        timeout=120,
    )
    response.raise_for_status()
    embeddings = response.json()["embeddings"]
    if len(embeddings) != len(texts):
        raise RuntimeError("Ollama returned an unexpected number of embeddings")
    return embeddings


def build(force: bool = False) -> None:
    if TARGET.exists() and not force:
        print(f"Knowledge index already exists: {TARGET}")
        return

    chunks = []
    for path in sorted(KNOWLEDGE_DIR.glob("*.md")):
        chunks.extend(chunks_for_document(path))
    if not chunks:
        raise RuntimeError("No knowledge chunks found")

    vectors = embed([chunk["content"] for chunk in chunks])
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    temporary = TARGET.with_suffix(".tmp.sqlite3")
    temporary.unlink(missing_ok=True)
    connection = sqlite3.connect(temporary)
    try:
        connection.execute("""
            CREATE TABLE chunks (
                chunk_id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                heading TEXT NOT NULL,
                content TEXT NOT NULL,
                embedding BLOB NOT NULL,
                dimensions INTEGER NOT NULL,
                embedding_model TEXT NOT NULL,
                content_sha256 TEXT NOT NULL
            )
            """)
        for chunk, vector in zip(chunks, vectors, strict=True):
            values = np.asarray(vector, dtype=np.float32)
            values /= max(float(np.linalg.norm(values)), 1e-12)
            connection.execute(
                "INSERT INTO chunks VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    chunk["chunk_id"],
                    chunk["source"],
                    chunk["heading"],
                    chunk["content"],
                    values.tobytes(),
                    len(values),
                    EMBED_MODEL,
                    hashlib.sha256(chunk["content"].encode()).hexdigest(),
                ),
            )
        connection.commit()
    finally:
        connection.close()
    os.replace(temporary, TARGET)
    print(
        json.dumps(
            {
                "index": str(TARGET),
                "chunks": len(chunks),
                "embedding_model": EMBED_MODEL,
            },
            indent=2,
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force", action="store_true", help="Rebuild an existing index"
    )
    args = parser.parse_args()
    build(force=args.force)


if __name__ == "__main__":
    main()
