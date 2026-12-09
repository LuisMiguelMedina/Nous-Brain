"""FastAPI + MCP HTTP server for Nous-Brain."""

from __future__ import annotations

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from typing import Annotated, Any

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from src.auth import AuthPrincipal, authenticate_bearer
from src.config import BrainSettings, load_settings
from src.indexer import LocalVectorSync, sync_knowledge_base
from src.search import list_areas, read_document, search_brain

log = logging.getLogger("nous_brain.server")

_SETTINGS: BrainSettings | None = None
_VECTOR_SYNC: LocalVectorSync | None = None


class SearchRequest(BaseModel):
    area: str = Field(min_length=1, max_length=120)
    query: str = Field(min_length=1, max_length=1000)
    limit: int = Field(default=5, ge=1, le=12)


class DocRequest(BaseModel):
    area: str = Field(min_length=1, max_length=120)
    rel_path: str = Field(min_length=1, max_length=500)


class SyncRequest(BaseModel):
    area: str | None = Field(default=None, max_length=120)


def _require_auth(authorization: str | None) -> AuthPrincipal:
    if _SETTINGS is None:
        raise HTTPException(status_code=503, detail="Server not initialized.")
    try:
        return authenticate_bearer(authorization, _SETTINGS)
    except PermissionError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


async def _periodic_sync_loop(settings: BrainSettings, vector_sync: LocalVectorSync | None) -> None:
    while True:
        try:
            summary = await asyncio.to_thread(
                sync_knowledge_base,
                settings,
                vector_sync=vector_sync,
            )
            log.info("Knowledge sync complete: %s", summary)
        except Exception:
            log.exception("Periodic knowledge sync failed.")
        await asyncio.sleep(settings.sync_interval_seconds)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global _SETTINGS, _VECTOR_SYNC
    _SETTINGS = load_settings()
    if _SETTINGS.vector_enabled and _SETTINGS.qdrant_url:
        try:
            _VECTOR_SYNC = LocalVectorSync(_SETTINGS.qdrant_url, _SETTINGS.embedding_model)
        except Exception as exc:
            log.warning("Vector index disabled (fallback to FTS5 only): %s", exc)
            _VECTOR_SYNC = None
    sync_task = asyncio.create_task(_periodic_sync_loop(_SETTINGS, _VECTOR_SYNC))
    try:
        yield
    finally:
        sync_task.cancel()
        try:
            await sync_task
        except asyncio.CancelledError:
            pass
        _SETTINGS = None
        _VECTOR_SYNC = None


app = FastAPI(title="Nous-Brain", version="0.1.0", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "vector_enabled": _VECTOR_SYNC is not None,
    }


@app.get("/v1/areas")
def api_list_areas(authorization: Annotated[str | None, Header()] = None) -> dict[str, Any]:
    principal = _require_auth(authorization)
    assert _SETTINGS is not None
    areas = [a for a in list_areas(_SETTINGS) if principal.can_access_area(a["area"])]
    return {"areas": areas}


@app.post("/v1/search")
async def api_search(
    body: SearchRequest,
    authorization: Annotated[str | None, Header()] = None,
) -> dict[str, Any]:
    principal = _require_auth(authorization)
    assert _SETTINGS is not None
    if not principal.can_access_area(body.area):
        raise HTTPException(status_code=403, detail=f"Token not authorized for area '{body.area}'.")
    hits = await asyncio.to_thread(
        search_brain,
        _SETTINGS,
        area=body.area,
        query=body.query,
        limit=body.limit,
        vector_sync=_VECTOR_SYNC,
    )
    return {
        "area": body.area,
        "hits": [
            {
                "rel_path": h.rel_path,
                "title": h.title,
                "excerpt": h.excerpt,
                "score": h.score,
                "source": h.source,
            }
            for h in hits
        ],
    }


@app.post("/v1/doc")
def api_get_doc(
    body: DocRequest,
    authorization: Annotated[str | None, Header()] = None,
) -> dict[str, Any]:
    principal = _require_auth(authorization)
    assert _SETTINGS is not None
    if not principal.can_access_area(body.area):
        raise HTTPException(status_code=403, detail=f"Token not authorized for area '{body.area}'.")
    content = read_document(_SETTINGS, area=body.area, rel_path=body.rel_path)
    if content is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"area": body.area, "rel_path": body.rel_path, "content": content}


@app.post("/v1/sync")
async def api_sync(
    body: SyncRequest | None = None,
    authorization: Annotated[str | None, Header()] = None,
) -> dict[str, Any]:
    principal = _require_auth(authorization)
    assert _SETTINGS is not None
    if not principal.is_admin:
        raise HTTPException(status_code=403, detail="Admin token required to trigger sync.")
    summary = await asyncio.to_thread(
        sync_knowledge_base,
        _SETTINGS,
        vector_sync=_VECTOR_SYNC,
        target_area=body.area if body else None,
    )
    return summary


_MCP_TOOLS = [
    {
        "name": "brain_list_areas",
        "description": "List knowledge areas accessible to your personal Nous-Brain token.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "brain_search",
        "description": "Search a specific personal knowledge area in Nous-Brain (0-token hybrid FTS5 + local vector search).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "area": {"type": "string", "description": "Knowledge area folder name."},
                "query": {"type": "string", "description": "Search query."},
                "limit": {"type": "integer", "default": 5, "minimum": 1, "maximum": 12},
            },
            "required": ["area", "query"],
        },
    },
    {
        "name": "brain_get_doc",
        "description": "Read the full contents of a document inside a Nous-Brain area.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "area": {"type": "string"},
                "rel_path": {"type": "string"},
            },
            "required": ["area", "rel_path"],
        },
    },
]


@app.post("/mcp")
async def mcp_endpoint(
    payload: dict[str, Any],
    authorization: Annotated[str | None, Header()] = None,
) -> dict[str, Any]:
    principal = _require_auth(authorization)
    assert _SETTINGS is not None
    req_id = payload.get("id")
    method = str(payload.get("method", ""))
    params = payload.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "nous-brain", "version": "0.1.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": _MCP_TOOLS}}

    if method == "tools/call":
        name = str(params.get("name", ""))
        args = params.get("arguments") or {}
        if name == "brain_list_areas":
            areas = [a for a in list_areas(_SETTINGS) if principal.can_access_area(a["area"])]
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(areas, ensure_ascii=False)}]},
            }
        if name == "brain_search":
            area = str(args.get("area", ""))
            query = str(args.get("query", ""))
            limit = int(args.get("limit", 5))
            if not principal.can_access_area(area):
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32003, "message": f"Forbidden area: {area}"},
                }
            hits = await asyncio.to_thread(
                search_brain,
                _SETTINGS,
                area=area,
                query=query,
                limit=limit,
                vector_sync=_VECTOR_SYNC,
            )
            data = [
                {"rel_path": h.rel_path, "title": h.title, "excerpt": h.excerpt, "score": h.score}
                for h in hits
            ]
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}]},
            }
        if name == "brain_get_doc":
            area = str(args.get("area", ""))
            rel_path = str(args.get("rel_path", ""))
            if not principal.can_access_area(area):
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32003, "message": f"Forbidden area: {area}"},
                }
            doc = read_document(_SETTINGS, area=area, rel_path=rel_path)
            if doc is None:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32004, "message": "Document not found."},
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": doc}]},
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Unsupported method: {method}"},
    }
