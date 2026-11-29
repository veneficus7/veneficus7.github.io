#!/usr/bin/env python3
"""Checks the site before it deploys. Standard library only, so it runs anywhere with Python 3.8+.

    python scripts/check_site.py

It fails (exit code 1) when:
  * a local link or image points to a file that doesn't exist, or to a #fragment with no matching id
  * an <img> has no alt attribute (alt="" is fine for decoration)
  * a page has no lang, no <title>, or not exactly one <h1>
  * the home page is missing a required section: about, education, projects, contact
  * something that looks like a phone number or a plain email address appears in the HTML
External links (https://...) are not fetched; check those by hand.
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_SECTIONS = ["about", "education", "projects", "contact"]
SKIP_DIRS = {".git", ".github", "node_modules", "scripts"}

PHONE = re.compile(r"(?<![\w/.-])(?:\+\d{1,3}[\s-]?)?\(?0?\d{2,3}\)?[\s-]\d{3,4}[\s-]\d{4}(?![\w-])")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.links: list[tuple[str, str]] = []  # (tag, url)
        self.imgs_without_alt: list[str] = []
        self.h1_count = 0
        self.lang = None
        self.has_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self.has_title = True
        if tag == "h1":
            self.h1_count += 1
        if tag == "img" and "alt" not in a:
            self.imgs_without_alt.append(a.get("src") or "?")
        for attr in ("href", "src"):
            if a.get(attr) and tag in {"a", "link", "img", "script", "source"}:
                self.links.append((tag, a[attr]))


def html_files() -> list[Path]:
    return sorted(p for p in ROOT.rglob("*.html") if not SKIP_DIRS & set(p.relative_to(ROOT).parts))


def parse(path: Path) -> Page:
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    return page


def main() -> int:
    errors: list[str] = []
    pages = {path: parse(path) for path in html_files()}

    for path, page in pages.items():
        name = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")

        if not page.lang:
            errors.append(f"{name}: <html> has no lang attribute")
        if not page.has_title:
            errors.append(f"{name}: no <title>")
        if page.h1_count != 1:
            errors.append(f"{name}: expected exactly one <h1>, found {page.h1_count}")
        for src in page.imgs_without_alt:
            errors.append(f"{name}: <img src=\"{src}\"> has no alt attribute")
        for match in PHONE.finditer(text):
            errors.append(f"{name}: looks like a phone number: {match.group(0)!r}")
        for match in EMAIL.finditer(text):
            errors.append(f"{name}: plain email address in the HTML: {match.group(0)!r} (see email.js)")

        for tag, url in page.links:
            parts = urlsplit(url)
            if parts.scheme or url.startswith("//"):
                continue  # external (https:, mailto:) — not checked here
            target = path if not parts.path else (
                ROOT / unquote(parts.path).lstrip("/") if parts.path.startswith("/")
                else path.parent / unquote(parts.path)
            )
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                errors.append(f"{name}: <{tag}> points to a missing file: {url}")
                continue
            if parts.fragment and target.suffix == ".html":
                ids = pages[target.resolve()].ids if target.resolve() in pages else parse(target).ids
                if parts.fragment not in ids:
                    errors.append(f"{name}: <{tag}> points to #{parts.fragment}, which has no matching id")

    home = pages.get(ROOT / "index.html")
    if home is None:
        errors.append("index.html is missing")
    else:
        for section in REQUIRED_SECTIONS:
            if section not in home.ids:
                errors.append(f"index.html: required section #{section} is missing")

    if not (ROOT / "404.html").exists():
        errors.append("404.html is missing")

    for line in errors:
        print(f"FAIL  {line}")
    print(f"Checked {len(pages)} page(s): {'all good' if not errors else f'{len(errors)} problem(s)'}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
