"""Download all Python 3.14 (es) Sphinx .rst sources using Python stdlib."""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASE_URL = "https://python-docs-es.readthedocs.io/es/3.14"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def _get_text(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def fetch_docnames(base_url: str) -> list[str]:
    js = _get_text(f"{base_url}/searchindex.js", timeout=30)
    m = re.search(r'"?docnames"?\s*:\s*(\[[^\]]+\])', js)
    if not m:
        raise RuntimeError("Could not find docnames in searchindex.js")
    return [str(d) for d in json.loads(m.group(1))]


def download_one(docname: str, out_dir: Path, base_url: str) -> tuple[str, bool]:
    target = out_dir / f"{docname}.rst"
    if target.is_file() and target.stat().st_size > 0:
        return docname, True
    url = f"{base_url}/_sources/{docname}.rst.txt"
    for attempt in range(3):
        try:
            text = _get_text(url, timeout=25)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
            return docname, True
        except urllib.error.HTTPError as exc:
            if exc.code in {404, 410}:
                return docname, False
        except Exception:
            pass
        time.sleep(0.4 * (attempt + 1))
    return docname, False


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("knowledge/Python314")
    base_url = (sys.argv[2] if len(sys.argv) > 2 else BASE_URL).rstrip("/")
    out_dir.mkdir(parents=True, exist_ok=True)
    docnames = fetch_docnames(base_url)
    print(f"Found {len(docnames)} documents at {base_url}.", flush=True)

    ok = 0
    failed = 0
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [pool.submit(download_one, name, out_dir, base_url) for name in docnames]
        for fut in as_completed(futures):
            _, success = fut.result()
            if success:
                ok += 1
            else:
                failed += 1
    print(f"Downloaded: {ok}/{len(docnames)} (missing/failed: {failed})", flush=True)


if __name__ == "__main__":
    main()
