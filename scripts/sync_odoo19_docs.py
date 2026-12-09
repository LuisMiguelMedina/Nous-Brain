"""Download all Odoo 19 (es_419) Sphinx .rst sources into knowledge/odoo19/."""

from __future__ import annotations

import asyncio
import json
import re
import sys
from pathlib import Path

import httpx

BASE_URL = "https://www.odoo.com/documentation/19.0/es_419"


async def fetch_docnames(client: httpx.AsyncClient) -> list[str]:
    for attempt in range(4):
        try:
            resp = await client.get(f"{BASE_URL}/searchindex.js", timeout=30.0)
            resp.raise_for_status()
            m = re.search(r"docnames\s*:\s*(\[[^\]]+\])", resp.text)
            if not m:
                raise RuntimeError("Could not find docnames in searchindex.js")
            return [str(d) for d in json.loads(m.group(1))]
        except Exception:
            if attempt == 3:
                raise
            await asyncio.sleep(1.5 * (attempt + 1))
    return []


async def download_one(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    docname: str,
    out_dir: Path,
) -> tuple[str, bool]:
    target = out_dir / f"{docname}.rst"
    if target.is_file() and target.stat().st_size > 0:
        return docname, True
    url = f"{BASE_URL}/_sources/{docname}.rst.txt"
    async with sem:
        for attempt in range(3):
            try:
                resp = await client.get(url, timeout=20.0)
                if resp.status_code == 404:
                    return docname, False
                resp.raise_for_status()
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(resp.text, encoding="utf-8")
                return docname, True
            except Exception:
                if attempt == 2:
                    return docname, False
                await asyncio.sleep(0.5 * (attempt + 1))
    return docname, False


async def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("knowledge/odoo19")
    out_dir.mkdir(parents=True, exist_ok=True)

    limits = httpx.Limits(max_connections=12, max_keepalive_connections=8)
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    async with httpx.AsyncClient(limits=limits, headers=headers, follow_redirects=True) as client:
        docnames = await fetch_docnames(client)
        print(f"Found {len(docnames)} Odoo 19 es_419 documents.")
        sem = asyncio.Semaphore(10)
        results = await asyncio.gather(
            *(download_one(client, sem, name, out_dir) for name in docnames)
        )

    ok = sum(1 for _, success in results if success)
    failed = [name for name, success in results if not success]
    print(f"Downloaded: {ok}/{len(docnames)} (missing/failed: {len(failed)})")


if __name__ == "__main__":
    asyncio.run(main())
