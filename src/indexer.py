"""Incremental 0-token indexer for SQLite FTS5 and optional local FastEmbed Qdrant."""

from __future__ import annotations

import hashlib
import logging
import sqlite3
import uuid
from pathlib import Path
from typing import Any

from src.config import BrainSettings

log = logging.getLogger("nous_brain.indexer")

SUPPORTED_EXTENSIONS = {
    ".md", ".txt", ".rst", ".json", ".yaml", ".yml", ".pdf",
    ".py", ".xml", ".js", ".ts", ".scss", ".css",
}
MAX_FILE_BYTES = 512 * 1024
SKIP_PATH_PARTS = {"i18n", "node_modules", "__pycache__", ".git"}


def init_db(db_path: Path) -> None:
    """Create SQLite FTS5 tables if they do not exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=30.0)
    try:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS documents (
                area TEXT NOT NULL,
                rel_path TEXT NOT NULL,
                title TEXT NOT NULL,
                sha256 TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                PRIMARY KEY (area, rel_path)
            );
            CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
                area UNINDEXED,
                rel_path UNINDEXED,
                title,
                chunk_index UNINDEXED,
                content,
                tokenize='unicode61 remove_diacritics 1'
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def _extract_text(file_path: Path) -> str:
    """Extract UTF-8 text from Markdown/text/config or PDF files."""
    if file_path.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(file_path))
            pages = [page.extract_text() or "" for page in reader.pages]
            return "\n\n".join(p.strip() for p in pages if p.strip())
        except Exception as exc:
            log.warning("Could not extract PDF %s: %s", file_path, exc)
            return ""
    return file_path.read_text(encoding="utf-8", errors="replace")


def _extract_title(text: str, rel_path: str) -> str:
    """Extract first Markdown heading or fall back to filename stem."""
    for line in text.splitlines()[:20]:
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return Path(rel_path).stem


def chunk_text(text: str, *, chunk_size: int, overlap: int) -> list[str]:
    """Split text into overlapping character chunks aligned on line/word boundaries."""
    cleaned = text.strip()
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: list[str] = []
    start = 0
    n = len(cleaned)
    while start < n:
        end = min(n, start + chunk_size)
        if end < n:
            nl = cleaned.rfind("\n", start + chunk_size // 2, end)
            if nl != -1:
                end = nl
        chunk = cleaned[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= n:
            break
        start = max(start + 1, end - overlap)
    return chunks


class LocalVectorSync:
    """Optional Qdrant + FastEmbed local vector store (0 external API tokens)."""

    def __init__(self, qdrant_url: str, model_name: str) -> None:
        from fastembed import TextEmbedding
        from qdrant_client import QdrantClient

        self._client = QdrantClient(url=qdrant_url, timeout=20, check_compatibility=False)
        self._embedder = TextEmbedding(model_name=model_name)
        self._dim: int | None = None

    def _collection_name(self, area: str) -> str:
        safe = "".join(ch if ch.isalnum() or ch in ("_", "-") else "_" for ch in area.lower())
        return f"brain_{safe}"

    def _ensure_collection(self, area: str, vector_size: int) -> str:
        name = self._collection_name(area)
        if not self._client.collection_exists(name):
            from qdrant_client.models import Distance, VectorParams

            self._client.create_collection(
                collection_name=name,
                vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
            )
        return name

    def delete_doc(self, area: str, rel_path: str) -> None:
        name = self._collection_name(area)
        if not self._client.collection_exists(name):
            return
        from qdrant_client.models import FieldCondition, Filter, FilterSelector, MatchValue

        self._client.delete(
            collection_name=name,
            points_selector=FilterSelector(
                filter=Filter(
                    must=[FieldCondition(key="rel_path", match=MatchValue(value=rel_path))]
                )
            ),
        )

    def upsert_doc(self, area: str, rel_path: str, title: str, chunks: list[str]) -> None:
        if not chunks:
            return
        from qdrant_client.models import PointStruct

        vectors = [list(map(float, v)) for v in self._embedder.embed(chunks)]
        name = self._ensure_collection(area, len(vectors[0]))
        self.delete_doc(area, rel_path)
        points = [
            PointStruct(
                id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"{area}:{rel_path}#chunk:{idx}")),
                vector=vec,
                payload={
                    "area": area,
                    "rel_path": rel_path,
                    "title": title,
                    "chunk_index": idx,
                    "chunk_text": chunk,
                },
            )
            for idx, (chunk, vec) in enumerate(zip(chunks, vectors, strict=True))
        ]
        self._client.upsert(collection_name=name, points=points)

    def query(self, area: str, query_text: str, limit: int) -> list[dict[str, Any]]:
        name = self._collection_name(area)
        if not self._client.collection_exists(name):
            return []
        vec = list(map(float, next(self._embedder.embed([query_text]))))
        res = self._client.query_points(
            collection_name=name,
            query=vec,
            limit=limit,
            with_payload=True,
        )
        hits: list[dict[str, Any]] = []
        for pt in res.points or []:
            payload = pt.payload or {}
            hits.append(
                {
                    "area": area,
                    "rel_path": str(payload.get("rel_path", "")),
                    "title": str(payload.get("title", "")),
                    "chunk_index": int(payload.get("chunk_index", 0) or 0),
                    "excerpt": str(payload.get("chunk_text", "")),
                    "score": float(pt.score or 0.0),
                }
            )
        return hits


def sync_knowledge_base(
    settings: BrainSettings,
    *,
    vector_sync: LocalVectorSync | None = None,
    target_area: str | None = None,
) -> dict[str, int]:
    """Incrementally sync files from settings.knowledge_dir/<area> into SQLite FTS5 & Qdrant."""
    init_db(settings.db_path)
    settings.knowledge_dir.mkdir(parents=True, exist_ok=True)

    areas = [
        d for d in sorted(settings.knowledge_dir.iterdir())
        if d.is_dir() and not d.name.startswith(".") and (target_area is None or d.name == target_area)
    ]

    conn = sqlite3.connect(str(settings.db_path), timeout=30.0)
    updated = 0
    removed = 0
    unchanged = 0

    try:
        for area_dir in areas:
            area = area_dir.name
            existing_rows = conn.execute(
                "SELECT rel_path, sha256 FROM documents WHERE area = ?",
                (area,),
            ).fetchall()
            existing_hashes = {row[0]: row[1] for row in existing_rows}
            seen_paths: set[str] = set()

            for file_path in sorted(area_dir.rglob("*")):
                if not file_path.is_file():
                    continue
                if file_path.name.startswith(".") or file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                    continue
                if file_path.name.endswith((".min.js", ".min.css")):
                    continue
                rel_path = file_path.relative_to(area_dir).as_posix()
                if any(part in SKIP_PATH_PARTS for part in file_path.relative_to(area_dir).parts):
                    continue
                if file_path.stat().st_size > MAX_FILE_BYTES:
                    continue
                seen_paths.add(rel_path)

                raw_bytes = file_path.read_bytes()
                digest = hashlib.sha256(raw_bytes).hexdigest()
                if existing_hashes.get(rel_path) == digest:
                    unchanged += 1
                    continue

                text = _extract_text(file_path)
                title = _extract_title(text, rel_path)
                chunks = chunk_text(
                    text,
                    chunk_size=settings.chunk_size,
                    overlap=settings.chunk_overlap,
                )

                conn.execute(
                    "DELETE FROM chunks_fts WHERE area = ? AND rel_path = ?",
                    (area, rel_path),
                )
                for idx, chunk in enumerate(chunks):
                    conn.execute(
                        "INSERT INTO chunks_fts (area, rel_path, title, chunk_index, content) VALUES (?, ?, ?, ?, ?)",
                        (area, rel_path, title, idx, chunk),
                    )
                conn.execute(
                    """
                    INSERT INTO documents (area, rel_path, title, sha256, updated_at)
                    VALUES (?, ?, ?, ?, datetime('now'))
                    ON CONFLICT(area, rel_path) DO UPDATE SET
                        title = excluded.title,
                        sha256 = excluded.sha256,
                        updated_at = datetime('now')
                    """,
                    (area, rel_path, title, digest),
                )
                use_vectors = vector_sync is not None and area not in settings.fts_only_areas
                if use_vectors:
                    try:
                        vector_sync.upsert_doc(area, rel_path, title, chunks)
                    except Exception as exc:
                        log.warning("Vector sync failed for %s/%s: %s", area, rel_path, exc)
                updated += 1
                commit_every = 10 if use_vectors else 100
                if updated % commit_every == 0:
                    conn.commit()

            for old_path in set(existing_hashes) - seen_paths:
                conn.execute(
                    "DELETE FROM chunks_fts WHERE area = ? AND rel_path = ?",
                    (area, old_path),
                )
                conn.execute(
                    "DELETE FROM documents WHERE area = ? AND rel_path = ?",
                    (area, old_path),
                )
                if vector_sync is not None:
                    try:
                        vector_sync.delete_doc(area, old_path)
                    except Exception as exc:
                        log.warning("Vector delete failed for %s/%s: %s", area, old_path, exc)
                removed += 1

        conn.commit()
    finally:
        conn.close()

    return {"updated": updated, "removed": removed, "unchanged": unchanged, "areas": len(areas)}
