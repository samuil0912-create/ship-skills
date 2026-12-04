#!/usr/bin/env python3
"""Pre-launch HTML audit for the ship-check skill. Standard library only.

Usage:
  audit.py page.html | https://site.com | folder/ --all  [--json]
Exit code 1 if any blocker is found.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

BLOCKER, WARN = "blocker", "warning"
PLACEHOLDER = re.compile(r"lorem ipsum|\bTODO\b|\bFIXME\b|example\.com|your (company|name) here", re.I)
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


@dataclass
class Page:
    lang: str | None = None
    title: str = ""
    metas: dict[str, str] = field(default_factory=dict)
    links: list[dict[str, str]] = field(default_factory=list)
    headings: list[int] = field(default_factory=list)
    imgs_no_alt: int = 0
    imgs: int = 0
    empty_links: int = 0
    hash_links: int = 0
    empty_buttons: int = 0
    inputs: list[dict[str, str]] = field(default_factory=list)
    label_for: set[str] = field(default_factory=set)
    http_resources: list[str] = field(default_factory=list)
    console_logs: int = 0
    text: list[str] = field(default_factory=list)


class Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.p = Page()
        self.stack: list[tuple[str, dict[str, str], list[str]]] = []
        self.label_depth = 0
        self.in_script = False

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        p = self.p
        if tag == "html":
            p.lang = a.get("lang") or None
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                p.metas[key] = a.get("content", "")
            if a.get("charset"):
                p.metas["charset"] = a["charset"]
        elif tag == "link":
            p.links.append(a)
        elif re.fullmatch(r"h[1-6]", tag):
            p.headings.append(int(tag[1]))
        elif tag == "img":
            p.imgs += 1
            if "alt" not in a:
                p.imgs_no_alt += 1
        elif tag == "label":
            self.label_depth += 1
            if a.get("for"):
                p.label_for.add(a["for"])
        elif tag in ("input", "select", "textarea"):
            if a.get("type", "").lower() not in ("hidden", "submit", "button", "image", "reset"):
                a["_in_label"] = "1" if self.label_depth else ""
                p.inputs.append(a)
        elif tag == "script":
            self.in_script = True
        for attr in ("src", "href"):
            v = a.get(attr, "")
            if v.startswith("http://") and tag in ("img", "script", "link", "iframe", "source", "video", "audio"):
                p.http_resources.append(v)
        if tag not in VOID:
            self.stack.append((tag, a, []))

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False
        if tag == "label":
            self.label_depth = max(0, self.label_depth - 1)
        while self.stack:
            t, a, txt = self.stack.pop()
            inner = "".join(txt).strip()
            if self.stack:
                self.stack[-1][2].append(inner)
            if t == tag:
                self._close(t, a, inner)
                break

    def _close(self, tag, a, inner):
        p = self.p
        if tag == "title":
            p.title = inner
        elif tag == "a":
            if not inner and not a.get("aria-label") and not a.get("title") and "<img" not in inner:
                if not a.get("_has_img"):
                    p.empty_links += 1
            if a.get("href", "").strip() in ("#", "", "javascript:void(0)"):
                p.hash_links += 1
        elif tag == "button":
            if not inner and not a.get("aria-label") and not a.get("title"):
                p.empty_buttons += 1

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_data(self, data):
        if self.in_script:
            self.p.console_logs += data.count("console.log(")
            return
        self.p.text.append(data)
        if self.stack:
            self.stack[-1][2].append(data)


def _mark_img_links(html: str) -> str:
    # an <a> that wraps an <img alt="..."> is not an empty link
    return re.sub(r"<a\b([^>]*)>(\s*<img\b[^>]*\balt=\"[^\"]+\"[^>]*>)",
                  r'<a\1 _has_img="1">\2', html, flags=re.I)


def audit_html(html: str, source: str) -> list[tuple[str, str]]:
    parser = Parser()
    parser.feed(_mark_img_links(html))
    p = parser.p
    out: list[tuple[str, str]] = []
    add = lambda level, msg: out.append((level, msg))

    if not p.title:
        add(BLOCKER, "missing <title>")
    elif not 10 <= len(p.title) <= 65:
        add(WARN, f"<title> is {len(p.title)} chars (aim for 10–65): {p.title[:70]!r}")
    desc = p.metas.get("description", "")
    if not desc:
        add(BLOCKER, "missing meta description")
    elif not 50 <= len(desc) <= 165:
        add(WARN, f"meta description is {len(desc)} chars (aim for 50–165)")
    if not p.lang:
        add(WARN, "<html> has no lang attribute")
    if "viewport" not in p.metas:
        add(BLOCKER, "missing <meta name=viewport> (page will be tiny on phones)")
    rels = {(l.get("rel") or "").lower() for l in p.links}
    if not any("icon" in r for r in rels):
        add(WARN, "no favicon <link rel=icon>")
    if "canonical" not in rels:
        add(WARN, "no canonical link")
    for key in ("og:title", "og:description", "og:image"):
        if key not in p.metas:
            add(WARN, f"missing {key} (link previews in messengers/social will be bare)")
    if "twitter:card" not in p.metas:
        add(WARN, "missing twitter:card")
    robots = p.metas.get("robots", "").lower()
    if "noindex" in robots:
        add(BLOCKER, "meta robots contains noindex: search engines will skip this page")

    h1 = p.headings.count(1)
    if h1 == 0:
        add(BLOCKER, "no <h1>")
    elif h1 > 1:
        add(WARN, f"{h1} <h1> elements (use one)")
    for prev, cur in zip(p.headings, p.headings[1:]):
        if cur > prev + 1:
            add(WARN, f"heading level jumps from h{prev} to h{cur}")
            break

    if p.imgs_no_alt:
        add(WARN, f"{p.imgs_no_alt} of {p.imgs} images have no alt attribute")
    if p.empty_links:
        add(WARN, f"{p.empty_links} links have no text or aria-label")
    if p.hash_links:
        add(BLOCKER, f"{p.hash_links} links point to '#' or nowhere (unfinished?)")
    if p.empty_buttons:
        add(WARN, f"{p.empty_buttons} buttons have no text or aria-label")
    unlabeled = [i for i in p.inputs
                 if not i.get("_in_label") and i.get("id") not in p.label_for
                 and not i.get("aria-label") and not i.get("aria-labelledby")]
    if unlabeled:
        add(WARN, f"{len(unlabeled)} form fields have no label (placeholder alone is not a label)")
    if p.http_resources and source.startswith("https://"):
        add(BLOCKER, f"{len(p.http_resources)} resources load over http on an https page")
    elif p.http_resources:
        add(WARN, f"{len(p.http_resources)} resources load over plain http")
    if p.console_logs:
        add(WARN, f"{p.console_logs} console.log calls in inline scripts")
    m = PLACEHOLDER.search(" ".join(p.text))
    if m:
        add(BLOCKER, f"placeholder text found: {m.group(0)!r}")
    return out


def load(target: str) -> str:
    if target.startswith(("http://", "https://")):
        req = urllib.request.Request(target, headers={"User-Agent": "ship-check/1.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read().decode(r.headers.get_content_charset() or "utf-8", "replace")
    return Path(target).read_text(encoding="utf-8", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("target")
    ap.add_argument("--all", action="store_true", help="audit every .html file in a folder")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.all:
        targets = sorted(str(f) for f in Path(a.target).rglob("*.html"))
    else:
        targets = [a.target]

    results = {t: audit_html(load(t), t) for t in targets}
    blockers = sum(1 for r in results.values() for lvl, _ in r if lvl == BLOCKER)

    if a.json:
        print(json.dumps({t: [{"level": l, "message": m} for l, m in r] for t, r in results.items()},
                         ensure_ascii=False, indent=2))
    else:
        for t, r in results.items():
            print(f"\n== {t}")
            if not r:
                print("  ✅ no issues found")
            for lvl, msg in sorted(r, key=lambda x: x[0] != BLOCKER):
                print(f"  {'🚫' if lvl == BLOCKER else '⚠️ '} {msg}")
        print(f"\n{blockers} blocker(s), "
              f"{sum(len(r) for r in results.values()) - blockers} warning(s) in {len(results)} page(s)")
    return 1 if blockers else 0


if __name__ == "__main__":
    sys.exit(main())
