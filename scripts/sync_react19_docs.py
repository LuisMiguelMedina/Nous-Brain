"""Download all official React 19 Markdown docs listed in react.dev/llms.txt."""

from __future__ import annotations

import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse

LLMS_TXT_URL = "https://react.dev/llms.txt"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def _get_text(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def fetch_markdown_urls(llms_url: str) -> list[str]:
    text = _get_text(llms_url, timeout=30)
    urls = re.findall(r"\((https://react\.dev/[^)\s]+\.md)\)", text)
    seen: set[str] = set()
    unique: list[str] = []
    for u in urls:
        clean = u.strip()
        if clean not in seen:
            seen.add(clean)
            unique.append(clean)
    return unique


def url_to_rel_path(url: str) -> Path:
    slug = urlparse(url).path.strip("/")
    safe = re.sub(r"[^a-zA-Z0-9._/\-]", "_", slug)
    return Path(safe)


def download_one(url: str, out_dir: Path) -> tuple[str, bool]:
    target = out_dir / url_to_rel_path(url)
    if target.is_file() and target.stat().st_size > 0:
        return url, True
    for attempt in range(3):
        try:
            md = _get_text(url, timeout=25)
            if len(md.strip()) < 20:
                return url, False
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(f"<!-- Source: {url} -->\n\n{md}", encoding="utf-8")
            return url, True
        except urllib.error.HTTPError as exc:
            if exc.code in {404, 410}:
                return url, False
        except Exception:
            pass
        time.sleep(0.4 * (attempt + 1))
    return url, False


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("knowledge/React19")
    out_dir.mkdir(parents=True, exist_ok=True)
    urls = fetch_markdown_urls(LLMS_TXT_URL)
    print(f"Found {len(urls)} Markdown URLs in {LLMS_TXT_URL}.", flush=True)

    ok = 0
    failed = 0
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [pool.submit(download_one, u, out_dir) for u in urls]
        for fut in as_completed(futures):
            _, success = fut.result()
            if success:
                ok += 1
            else:
                failed += 1
    print(f"Downloaded: {ok}/{len(urls)} (missing/failed: {failed})", flush=True)


if __name__ == "__main__":
    main()
