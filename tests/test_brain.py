"""Unit tests for Nous-Brain indexing, scoped auth, FTS5 search, and MCP endpoint."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from src.config import BrainSettings
from src.indexer import sync_knowledge_base
from src.search import list_areas, read_document, search_brain


def _make_settings(tmp_path: Path) -> BrainSettings:
    knowledge = tmp_path / "knowledge"
    (knowledge / "odoo_patrones").mkdir(parents=True)
    (knowledge / "personal_dnd").mkdir(parents=True)

    (knowledge / "odoo_patrones" / "reglas.md").write_text(
        "# Reglas Odoo 19\n\nUsa siempre _inherit y super() en lugar de monkey-patching.\n",
        encoding="utf-8",
    )
    (knowledge / "personal_dnd" / "campana.md").write_text(
        "# Campaña Privada\n\nSecretos de mesa que la empresa no debe ver.\n",
        encoding="utf-8",
    )

    return BrainSettings(
        knowledge_dir=knowledge,
        db_path=tmp_path / "brain.db",
        qdrant_url=None,
        vector_enabled=False,
        embedding_model="intfloat/multilingual-e5-small",
        sync_interval_seconds=1800,
        chunk_size=1200,
        chunk_overlap=100,
        admin_token="admin-secret",
        scoped_tokens={"work-secret": {"odoo_patrones"}},
        fts_only_areas={"odoo-19-code"},
    )


def test_sync_and_area_isolation(tmp_path: Path) -> None:
    settings = _make_settings(tmp_path)
    res = sync_knowledge_base(settings)
    assert res["updated"] == 2
    assert res["areas"] == 2

    # Second run is incremental (0 updated)
    res2 = sync_knowledge_base(settings)
    assert res2["updated"] == 0
    assert res2["unchanged"] == 2

    # Area isolation: query in odoo_patrones never leaks personal_dnd
    hits = search_brain(settings, area="odoo_patrones", query="inherit super", limit=5)
    assert len(hits) == 1
    assert hits[0].rel_path == "reglas.md"

    leak = search_brain(settings, area="odoo_patrones", query="Secretos mesa", limit=5)
    assert leak == []

    # Path traversal protection
    assert read_document(settings, area="odoo_patrones", rel_path="../personal_dnd/campana.md") is None


def test_api_and_mcp_scoped_tokens(tmp_path: Path, monkeypatch) -> None:
    settings = _make_settings(tmp_path)
    sync_knowledge_base(settings)

    import src.server as srv

    monkeypatch.setattr(srv, "load_settings", lambda: settings)

    with TestClient(srv.app) as client:
        # Unauthenticated rejected
        assert client.get("/v1/areas").status_code == 401

        # Scoped work token sees only odoo_patrones
        work_hdr = {"Authorization": "Bearer work-secret"}
        areas_resp = client.get("/v1/areas", headers=work_hdr)
        assert areas_resp.status_code == 200
        assert [a["area"] for a in areas_resp.json()["areas"]] == ["odoo_patrones"]

        # Scoped work token blocked from personal_dnd
        blocked = client.post(
            "/v1/search",
            json={"area": "personal_dnd", "query": "Secretos", "limit": 3},
            headers=work_hdr,
        )
        assert blocked.status_code == 403

        # Scoped work token allowed in odoo_patrones via REST and MCP
        ok = client.post(
            "/v1/search",
            json={"area": "odoo_patrones", "query": "monkey-patching", "limit": 3},
            headers=work_hdr,
        )
        assert ok.status_code == 200
        assert ok.json()["hits"][0]["title"] == "Reglas Odoo 19"

        mcp_res = client.post(
            "/mcp",
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "brain_search",
                    "arguments": {"area": "odoo_patrones", "query": "inherit"},
                },
            },
            headers=work_hdr,
        )
        assert mcp_res.status_code == 200
        assert "Reglas Odoo 19" in mcp_res.json()["result"]["content"][0]["text"]
