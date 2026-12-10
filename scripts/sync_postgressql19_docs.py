"""Crawl and download PostgreSQL current documentation into clean Markdown."""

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

BASE_URL = "https://www.postgresql.org/docs/current"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


class _DocContentParser(HTMLParser):
    """Convert PostgreSQL #docContent HTML into clean, compact Markdown."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self._skip_depth = 0
        self._in_pre = False
        self._in_code = False
        self._list_depth = 0
        self._chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = dict(attrs)
        cls = (attr_map.get("class") or "").lower()
        if tag in {"script", "style", "svg", "noscript"} or "navheader" in cls or "navfooter" in cls:
            self._skip_depth += 1
            return
        if self._skip_depth > 0:
            return
        if tag in {"h1", "h2", "h3", "h4"}:
            self._chunks.append(f"\n\n{'#' * int(tag[1])} ")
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
        if tag in {"script", "style", "svg", "noscript"}:
            if self._skip_depth > 0:
                self._skip_depth -= 1
            return
        if self._skip_depth > 0:
            if tag == "div":
                self._skip_depth -= 1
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
            self._chunks.append(re.sub(r"\s+", " ", data))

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


def extract_links(page_html: str) -> list[str]:
    return list(dict.fromkeys(re.findall(r'href="([a-zA-Z0-9\-]+\.html)"', page_html)))


def html_to_markdown(page_html: str, source_url: str) -> str:
    m = re.search(r'(?is)<div id="docContent"[^>]*>(.*?)<div class="navfooter"', page_html)
    body = m.group(1) if m else page_html
    parser = _DocContentParser()
    parser.feed(body)
    parser.close()
    md = parser.get_markdown()
    return f"<!-- Source: {source_url} -->\n\n{md}"


def fetch_and_save(page_name: str, out_dir: Path) -> tuple[str, list[str], bool]:
    url = f"{BASE_URL}/{page_name}"
    target = out_dir / page_name.replace(".html", ".md")
    for attempt in range(3):
        try:
            page_html = _get_text(url, timeout=25)
            links = extract_links(page_html)
            if not (target.is_file() and target.stat().st_size > 0):
                md = html_to_markdown(page_html, url)
                if len(md.strip()) >= 40:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(md, encoding="utf-8")
            return page_name, links, True
        except urllib.error.HTTPError as exc:
            if exc.code in {404, 410}:
                return page_name, [], False
        except Exception:
            pass
        time.sleep(0.4 * (attempt + 1))
    return page_name, [], False


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("knowledge/PostgresSQL19")
    out_dir.mkdir(parents=True, exist_ok=True)

    visited: set[str] = set()
    frontier: list[str] = ["index.html"]
    ok = 0
    failed = 0

    with ThreadPoolExecutor(max_workers=16) as pool:
        while frontier:
            batch = [p for p in frontier if p not in visited]
            frontier = []
            if not batch:
                break
            visited.update(batch)
            futures = [pool.submit(fetch_and_save, p, out_dir) for p in batch]
            for fut in as_completed(futures):
                _, links, success = fut.result()
                if success:
                    ok += 1
                else:
                    failed += 1
                for link in links:
                    if link not in visited:
                        frontier.append(link)
            print(f"Progress: visited={len(visited)}, ok={ok}, failed={failed}, next={len(frontier)}", flush=True)

    print(f"Downloaded: {ok}/{len(visited)} (missing/failed: {failed})", flush=True)


if __name__ == "__main__":
    main()
