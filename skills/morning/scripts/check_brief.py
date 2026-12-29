#!/usr/bin/env python3
"""Check a rendered morning brief against its data snapshot.

Usage: python3 check_brief.py <brief-data.json> <page.html>
Exits 1 when a hard rule fails.
"""

from __future__ import annotations

import json
import re
import sys
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

SKIP_TAGS = {"head", "style", "script", "svg"}
MAX_WORDS = 700
MIN_SVGS = 25


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.skip = 0
        self.parts: list[str] = []
        self.tags: list[tuple[str, dict]] = []
        self.hrefs: list[str] = []
        self.classes: set[str] = set()
        self.scripts = 0
        self.images = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag in SKIP_TAGS:
            self.skip += 1
        if tag == "script":
            self.scripts += 1
        if tag in ("img", "iframe", "object", "embed"):
            self.images += 1
        if "class" in attrs:
            self.classes.update(attrs["class"].split())
        if tag == "a" and attrs.get("href"):
            self.hrefs.append(attrs["href"])

    def handle_startendtag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag in ("img", "iframe", "object", "embed"):
            self.images += 1

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)

    @property
    def text(self) -> str:
        return re.sub(r"\s+", " ", " ".join(self.parts)).strip()

    @property
    def words(self) -> int:
        return len(self.text.split())


def collect_urls(value, out: set[str]) -> None:
    if isinstance(value, str):
        if value.startswith(("http://", "https://", "t3code://")):
            out.add(value)
    elif isinstance(value, dict):
        for item in value.values():
            collect_urls(item, out)
    elif isinstance(value, list):
        for item in value:
            collect_urls(item, out)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    data_path, page_path = Path(argv[1]), Path(argv[2])
    errors: list[str] = []
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except Exception as error:
        print(f"error: cannot read data: {error}")
        return 1
    if not page_path.is_file():
        print(f"error: page not found: {page_path}")
        return 1
    html = page_path.read_text(encoding="utf-8")
    if "<!doctype html>" not in html[:80].lower():
        errors.append("page is not a complete HTML document")
    page = Page()
    page.feed(html)

    # Self-contained rendering.
    if page.scripts:
        errors.append(f"page has {page.scripts} script tag(s); keep it static inline HTML/CSS")
    if page.images:
        errors.append(f"page has {page.images} image/embed tag(s); use inline SVG instead")
    if re.search(r"<link\b", html, re.I):
        errors.append("page has a <link> tag; inline CSS must not be linked")
    if re.search(r"@import\b", html, re.I):
        errors.append("CSS has @import; no external stylesheets")
    if re.search(r"url\(\s*['\"]?https?://", html, re.I):
        errors.append("CSS references a remote URL")
    if re.search(r"<script\b|<img\b|<iframe\b", html, re.I):
        errors.append("page contains a script, image or iframe tag")

    # Word cap.
    words = page.words
    if words > MAX_WORDS:
        errors.append(f"visible text is {words} words; cap is {MAX_WORDS}")

    # Required sections from the bento template.
    required = [
        "board", "mast", "xrisk", "action", "wait", "linkedin", "plan",
        "reach", "build-lead", "oss-stats", "funnel", "cal", "needs", "sig",
    ]
    for name in required:
        if name not in page.classes:
            errors.append(f"missing template section: .{name}")
    if (data.get("social", {}).get("blog_seed") or {}) and "seed" not in page.classes:
        errors.append("missing blog seed tile (.seed)")
    if (data.get("job", {}).get("email") or {}) and "mail" not in page.classes:
        errors.append("missing email tile (.mail)")
    if data.get("oss", {}).get("external") and "external" not in page.classes:
        errors.append("missing external OSS tile (.external)")
    if data.get("oss", {}).get("failing") and "failing" not in page.classes:
        errors.append("missing failing CI tile (.failing)")

    # Inline icons.
    svgs = len(re.findall(r"<svg\b", html, re.I))
    if svgs < MIN_SVGS:
        errors.append(f"only {svgs} inline SVG icons; expected at least {MIN_SVGS}")

    # Every URL and action URL from the snapshot must appear verbatim.
    urls: set[str] = set()
    collect_urls(data, urls)
    unhrefs = {unescape(href) for href in page.hrefs}
    text = unescape(html)
    missing = [url for url in sorted(urls) if url not in unhrefs and url not in text]
    if missing:
        errors.append(f"{len(missing)} URL(s) from data are missing from the page: {missing[0]}")
    for action in data.get("action_urls", {}).values() if isinstance(data.get("action_urls"), dict) else []:
        if action not in unhrefs and action not in text:
            errors.append("an action URL from action_urls is missing")
    if 'href="#"' in html:
        errors.append("page has a placeholder href=\"#\"")

    # Data shape checks that affect rendering quality.
    channels = data.get("social", {}).get("channels") or []
    services = {str(ch.get("service", "")).lower() for ch in channels}
    if "x" not in services and "twitter" not in services:
        errors.append("social.channels needs an X channel")
    if "linkedin" not in services:
        errors.append("social.channels needs a LinkedIn channel")
    angles = data.get("social", {}).get("angles") or []
    if not 2 <= len(angles) <= 3:
        errors.append(f"social.angles should hold 2 or 3 items, got {len(angles)}")
    signals = data.get("signals") or []
    if not 2 <= len(signals) <= 3:
        errors.append(f"signals should hold 2 or 3 items, got {len(signals)}")
    for url in urls:
        if url.startswith("t3code://") and len(url) > 8000:
            errors.append("a t3code:// prompt link exceeds 8000 characters")
    for marker in ("{{", "}}", "NaN", "undefined"):
        if marker in page.text:
            errors.append(f"page text contains placeholder or broken value: {marker}")

    if errors:
        print(f"FAILED ({len(errors)} error(s))")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(f"OK · {words} words · {len(urls)} URLs · {svgs} inline icons")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
