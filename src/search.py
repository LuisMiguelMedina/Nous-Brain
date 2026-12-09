"""Hybrid 0-token search (SQLite FTS5 AND-first + optional local vector search)."""

from __future__ import annotations

import re
import sqlite3
import unicodedata
from dataclasses import dataclass
from typing import Any

from src.config import BrainSettings
from src.indexer import LocalVectorSync, init_db

_STOPWORDS = {
    "de", "la", "el", "en", "y", "o", "a", "los", "las", "un", "una", "unos", "unas",
    "del", "al", "por", "para", "con", "sin", "sobre", "entre", "que", "como", "cual",
    "donde", "cuando", "si", "no", "se", "su", "sus", "es", "son", "esta", "hay",
    "the", "of", "in", "to", "for", "and", "or", "is", "are", "with",
}


@dataclass(frozen=True)
class BrainHit:
    """Single search hit scoped to a specific knowledge area."""

    area: str
    rel_path: str
    title: str
    excerpt: str
    score: float
    source: str  # "fts" | "vector" | "hybrid"


def _fold(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower()


def _extract_tokens(query: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9_]{2,}", _fold(query))
    seen: set[str] = set()
    out: list[str] = []
    for tok in tokens:
        if tok in _STOPWORDS or tok in seen:
            continue
        seen.add(tok)
        out.append(tok)
        if len(out) >= 8:
            break
    return out


def search_area_fts(
    settings: BrainSettings,
    *,
    area: str,
    query: str,
    limit: int = 5,
) -> list[BrainHit]:
    """Run AND-first FTS5 search with BM25-filtered OR fallback."""
    init_db(settings.db_path)
    tokens = _extract_tokens(query)
    if not tokens:
        return []
    limit = max(1, min(limit, 12))

    sql = """
        SELECT rel_path, title, content, bm25(chunks_fts) AS score
        FROM chunks_fts
        WHERE area = ? AND chunks_fts MATCH ?
        ORDER BY score
        LIMIT ?
    """
    conn = sqlite3.connect(f"file:{settings.db_path}?mode=ro", uri=True)
    try:
        rows: list[tuple[str, str, str, float]] = []
        if len(tokens) >= 2:
            rows = conn.execute(sql, (area, " AND ".join(tokens), limit)).fetchall()
        if len(rows) < min(2, limit):
            or_rows = conn.execute(sql, (area, " OR ".join(tokens), limit)).fetchall()
            seen = {(r[0], r[2][:80]) for r in rows}
            for row in or_rows:
                key = (row[0], row[2][:80])
                if key in seen:
                    continue
                if float(row[3]) <= -0.5 or len(tokens) == 1:
                    rows.append(row)
                    seen.add(key)
                    if len(rows) >= limit:
                        break
    except sqlite3.Error:
        return []
    finally:
        conn.close()

    return [
        BrainHit(
            area=area,
            rel_path=str(rel_path),
            title=str(title),
            excerpt=str(content),
            score=round(abs(float(score)), 4),
            source="fts",
        )
        for rel_path, title, content, score in rows[:limit]
    ]


def search_brain(
    settings: BrainSettings,
    *,
    area: str,
    query: str,
    limit: int = 5,
    vector_sync: LocalVectorSync | None = None,
) -> list[BrainHit]:
    """Combine FTS5 lexical hits and local vector hits for a single area."""
    fts_hits = search_area_fts(settings, area=area, query=query, limit=limit)
    vec_hits: list[dict[str, Any]] = []
    if vector_sync is not None:
        try:
            vec_hits = vector_sync.query(area, query, limit)
        except Exception:
            vec_hits = []

    merged: dict[tuple[str, str], BrainHit] = {}
    for h in fts_hits:
        key = (h.rel_path, h.excerpt[:80])
        merged[key] = h

    for vh in vec_hits:
        key = (vh["rel_path"], vh["excerpt"][:80])
        if key in merged:
            prev = merged[key]
            merged[key] = BrainHit(
                area=area,
                rel_path=prev.rel_path,
                title=prev.title,
                excerpt=prev.excerpt,
                score=round(prev.score + float(vh["score"]) * 5.0, 4),
                source="hybrid",
            )
        else:
            merged[key] = BrainHit(
                area=area,
                rel_path=vh["rel_path"],
                title=vh["title"],
                excerpt=vh["excerpt"],
                score=round(float(vh["score"]), 4),
                source="vector",
            )

    ordered = sorted(merged.values(), key=lambda h: h.score, reverse=True)
    return ordered[:limit]


def list_areas(settings: BrainSettings) -> list[dict[str, Any]]:
    """List available knowledge areas and their indexed document counts."""
    init_db(settings.db_path)
    conn = sqlite3.connect(f"file:{settings.db_path}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            "SELECT area, COUNT(*) FROM documents GROUP BY area ORDER BY area"
        ).fetchall()
        counts = {str(r[0]): int(r[1]) for r in rows}
    finally:
        conn.close()

    areas: list[dict[str, Any]] = []
    if settings.knowledge_dir.is_dir():
        for d in sorted(settings.knowledge_dir.iterdir()):
            if d.is_dir() and not d.name.startswith("."):
                areas.append({"area": d.name, "documents": counts.get(d.name, 0)})
    return areas


def read_document(settings: BrainSettings, *, area: str, rel_path: str) -> str | None:
    """Safely read a full document inside settings.knowledge_dir/<area>."""
    area_root = (settings.knowledge_dir / area).resolve()
    target = (area_root / rel_path).resolve()
    if area_root not in target.parents or not target.is_file():
        return None
    return target.read_text(encoding="utf-8", errors="replace")
