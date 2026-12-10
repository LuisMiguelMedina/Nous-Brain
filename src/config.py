"""Configuration loader for Nous-Brain."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class BrainSettings:
    """Runtime settings loaded from environment variables."""

    knowledge_dir: Path
    db_path: Path
    qdrant_url: str | None
    vector_enabled: bool
    embedding_model: str
    sync_interval_seconds: int
    chunk_size: int
    chunk_overlap: int
    admin_token: str
    scoped_tokens: dict[str, set[str]]
    fts_only_areas: set[str]


def _parse_scoped_tokens(raw: str) -> dict[str, set[str]]:
    """Parse BRAIN_SCOPED_TOKENS (JSON object or 'tok:a,b;tok2:*' string)."""
    cleaned = raw.strip()
    if not cleaned:
        return {}
    if cleaned.startswith("{"):
        data = json.loads(cleaned)
        if not isinstance(data, dict):
            raise ValueError("BRAIN_SCOPED_TOKENS JSON must be an object.")
        return {
            str(tok).strip(): {str(a).strip() for a in areas if str(a).strip()}
            for tok, areas in data.items()
            if str(tok).strip() and isinstance(areas, list)
        }
    result: dict[str, set[str]] = {}
    for entry in cleaned.split(";"):
        entry = entry.strip()
        if not entry or ":" not in entry:
            continue
        tok, areas_csv = entry.split(":", 1)
        tok = tok.strip()
        if not tok:
            continue
        result[tok] = {a.strip() for a in areas_csv.split(",") if a.strip()}
    return result


def load_settings() -> BrainSettings:
    """Load BrainSettings from environment variables."""
    knowledge_dir = Path(os.environ.get("BRAIN_KNOWLEDGE_DIR", "/knowledge")).resolve()
    db_path = Path(os.environ.get("BRAIN_DB_PATH", "/data/nous_brain.db")).resolve()
    qdrant_url = os.environ.get("QDRANT_URL", "").strip() or None
    vector_enabled = os.environ.get("BRAIN_VECTOR_ENABLED", "true").strip().lower() in (
        "1",
        "true",
        "yes",
    )
    embedding_model = os.environ.get(
        "BRAIN_EMBEDDING_MODEL",
        "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    ).strip()
    sync_interval_seconds = int(os.environ.get("BRAIN_SYNC_INTERVAL_SECONDS", "1800"))
    chunk_size = int(os.environ.get("BRAIN_CHUNK_SIZE", "1800"))
    chunk_overlap = int(os.environ.get("BRAIN_CHUNK_OVERLAP", "200"))
    admin_token = os.environ.get("BRAIN_ADMIN_TOKEN", "").strip()
    scoped_tokens = _parse_scoped_tokens(os.environ.get("BRAIN_SCOPED_TOKENS", ""))
    fts_only_areas = {
        a.strip() for a in os.environ.get("BRAIN_FTS_ONLY_AREAS", "odoo-19-code,odoo-20-code").split(",") if a.strip()
    }

    return BrainSettings(
        knowledge_dir=knowledge_dir,
        db_path=db_path,
        qdrant_url=qdrant_url,
        vector_enabled=vector_enabled,
        embedding_model=embedding_model,
        sync_interval_seconds=max(30, sync_interval_seconds),
        chunk_size=max(300, chunk_size),
        chunk_overlap=max(0, min(chunk_overlap, 500)),
        admin_token=admin_token,
        scoped_tokens=scoped_tokens,
        fts_only_areas=fts_only_areas,
    )
