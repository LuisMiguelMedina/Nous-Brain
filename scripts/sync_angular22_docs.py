"""Download all Angular v22 (angular.dev) documentation pages as clean Markdown."""

from __future__ import annotations

import html
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

SITEMAP_URL = "https://angular.dev/sitemap.xml"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


class _MainMarkdownParser(HTMLParser):
    """Convert SSR HTML inside <main> into clean, compact Markdown."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self._skip_depth = 0
        self._in_pre = False
        self._in_code = False
        self._list_depth = 0
        self._chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in {"script", "style", "svg", "noscript", "button", "nav"}:
            self._skip_depth += 1
            return
        if self._skip_depth > 0:
            return
        if tag in {"h1", "h2", "h3", "h4"}:
            level = int(tag[1])
            self._chunks.append(f"\n\n{'#' * level} ")
        elif tag == "p":
            self._chunks.append("\n\n")
        elif tag == "br":
            self._chunks.append("\n")
        elif tag in {"ul", "ol"}:
            self._list_depth += 1
            self._chunks.append("\n")
        elif tag == "li":
            indent = "  " * max(0, self._list_depth - 1)
            self._chunks.append(f"\n{indent}- ")
        elif tag == "pre":
            self._in_pre = True
            self._chunks.append("\n\n```\n")
        elif tag == "code":
            self._in_code = True
            if not self._in_pre:
                self._chunks.append("`")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"script", "style", "svg", "noscript", "button", "nav"}:
            if self._skip_depth > 0:
                self._skip_depth -= 1
            return
        if self._skip_depth > 0:
            return
        if tag in {"h1", "h2", "h3", "h4", "p"}:
            self._chunks.append("\n")
        elif tag in {"ul", "ol"}:
            self._list_depth = max(0, self._list_depth - 1)
            self._chunks.append("\n")
        elif tag == "pre":
            self._in_pre = False
            self._chunks.append("\n```\n\n")
        elif tag == "code":
            if not self._in_pre and self._in_code:
                self._chunks.append("`")
            self._in_code = False

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return
        if self._in_pre:
            self._chunks.append(data)
        else:
            collapsed = re.sub(r"\s+", " ", data)
            self._chunks.append(collapsed)

    def handle_entityref(self, name: str) -> None:
        if self._skip_depth == 0:
            self._chunks.append(html.unescape(f"&{name};"))

    def handle_charref(self, name: str) -> None:
        if self._skip_depth == 0:
            self._chunks.append(html.unescape(f"&#{name};"))

    def get_markdown(self) -> str:
        raw = "".join(self._chunks)
        raw = re.sub(r"[ \t]+\n", "\n", raw)
        raw = re.sub(r"\n{3,}", "\n\n", raw)
        return raw.strip() + "\n"


def _get_text(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def fetch_sitemap_urls(sitemap_url: str) -> list[str]:
    xml = _get_text(sitemap_url, timeout=30)
    urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    seen: set[str] = set()
    unique: list[str] = []
    for u in urls:
        clean = u.strip().rstrip("/")
        if clean and clean not in seen and clean.startswith("https://angular.dev"):
            seen.add(clean)
            unique.append(clean)
    return unique


def html_to_markdown(page_html: str, source_url: str) -> str:
    m = re.search(r"(?is)<main[^>]*>(.*?)</main>", page_html)
    body = m.group(1) if m else page_html
    parser = _MainMarkdownParser()
    parser.feed(body)
    parser.close()
    md = parser.get_markdown()
    return f"<!-- Source: {source_url} -->\n\n{md}"


def url_to_rel_path(url: str) -> Path:
    parsed = urlparse(url)
    slug = parsed.path.strip("/")
    if not slug:
        return Path("index.md")
    safe = re.sub(r"[^a-zA-Z0-9._/\-]", "_", slug)
    return Path(f"{safe}.md")


def download_one(url: str, out_dir: Path) -> tuple[str, bool]:
    target = out_dir / url_to_rel_path(url)
    if target.is_file() and target.stat().st_size > 0:
        return url, True
    for attempt in range(3):
        try:
            page_html = _get_text(url, timeout=25)
            md = html_to_markdown(page_html, url)
            if len(md.strip()) < 40:
                return url, False
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(md, encoding="utf-8")
            return url, True
        except urllib.error.HTTPError as exc:
            if exc.code in {404, 410}:
                return url, False
        except Exception:
            pass
        time.sleep(0.4 * (attempt + 1))
    return url, False


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("knowledge/Angular22")
    out_dir.mkdir(parents=True, exist_ok=True)
    urls = fetch_sitemap_urls(SITEMAP_URL)
    print(f"Found {len(urls)} URLs in {SITEMAP_URL}.", flush=True)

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
            if (ok + failed) % 250 == 0:
                print(f"Progress: {ok + failed}/{len(urls)} (ok={ok}, failed={failed})", flush=True)
    print(f"Downloaded: {ok}/{len(urls)} (missing/failed: {failed})", flush=True)


if __name__ == "__main__":
    main()
