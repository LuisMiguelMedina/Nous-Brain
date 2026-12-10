"""Download all official Node.js latest API Markdown docs into knowledge/NodeJS26."""

from __future__ import annotations

import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASE_URL = "https://nodejs.org/docs/latest/api"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def _get_text(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def fetch_module_names(base_url: str) -> list[str]:
    index_md = _get_text(f"{base_url}/index.md", timeout=30)
    names = re.findall(r"\(([a-zA-Z0-9_\-]+)\.(?:html|md)\)", index_md)
    seen: set[str] = set()
    unique: list[str] = ["index"]
    seen.add("index")
    for n in names:
        if n not in seen and n != "all":
            seen.add(n)
            unique.append(n)
    return unique


def download_one(name: str, out_dir: Path, base_url: str) -> tuple[str, bool]:
    target = out_dir / f"{name}.md"
    if target.is_file() and target.stat().st_size > 0:
        return name, True
    url = f"{base_url}/{name}.md"
    for attempt in range(3):
        try:
            md = _get_text(url, timeout=25)
            if len(md.strip()) < 20:
                return name, False
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(f"<!-- Source: {url} -->\n\n{md}", encoding="utf-8")
            return name, True
        except urllib.error.HTTPError as exc:
            if exc.code in {404, 410}:
                return name, False
        except Exception:
            pass
        time.sleep(0.4 * (attempt + 1))
    return name, False


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("knowledge/NodeJS26")
    out_dir.mkdir(parents=True, exist_ok=True)
    names = fetch_module_names(BASE_URL)
    print(f"Found {len(names)} API modules at {BASE_URL}.", flush=True)

    ok = 0
    failed = 0
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [pool.submit(download_one, n, out_dir, BASE_URL) for n in names]
        for fut in as_completed(futures):
            _, success = fut.result()
            if success:
                ok += 1
            else:
                failed += 1
    print(f"Downloaded: {ok}/{len(names)} (missing/failed: {failed})", flush=True)


if __name__ == "__main__":
    main()
