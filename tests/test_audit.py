import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("audit", ROOT / "skills/ship-check/scripts/audit.py")
audit = importlib.util.module_from_spec(spec)
sys.modules["audit"] = audit
spec.loader.exec_module(audit)

GOOD = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Acme Plumbing – 24/7 repairs in Plovdiv</title>
<meta name="description" content="Licensed plumbers in Plovdiv. Leaks, boilers and drains fixed today, with a fixed price before we start.">
<link rel="canonical" href="https://acme.test/"><link rel="icon" href="/favicon.ico">
<meta property="og:title" content="Acme Plumbing"><meta property="og:description" content="24/7 repairs">
<meta property="og:image" content="https://acme.test/og.jpg"><meta name="twitter:card" content="summary_large_image">
</head><body><h1>Plumber in Plovdiv</h1><h2>Services</h2>
<a href="/book"><img src="logo.png" alt="Acme logo"></a>
<form><label for="e">Email</label><input id="e" type="email"><label>Phone <input type="tel"></label>
<button>Book now</button></form></body></html>"""

BAD = """<html><head><meta name="robots" content="noindex"></head><body>
<h2>Hi</h2><h4>x</h4><img src="a.png"><a href="#"></a><button></button>
<input placeholder="Email"><script>console.log(1)</script><p>Lorem ipsum dolor</p></body></html>"""


def msgs(html, src="page.html"):
    return audit.audit_html(html, src)


def test_good_page_is_clean():
    assert msgs(GOOD) == []


def test_bad_page_finds_everything():
    found = " | ".join(m for _, m in msgs(BAD))
    for needle in ["missing <title>", "meta description", "viewport", "noindex", "no <h1>",
                   "jumps from h2 to h4", "no alt", "point to '#'", "buttons have no text",
                   "form fields have no label", "console.log", "placeholder text", "lang"]:
        assert needle in found, needle
    assert any(level == audit.BLOCKER for level, _ in msgs(BAD))


def test_mixed_content_is_blocker_on_https():
    html = GOOD.replace('src="logo.png"', 'src="http://cdn.test/logo.png"')
    levels = [lvl for lvl, m in msgs(html, "https://acme.test") if "http" in m]
    assert levels == [audit.BLOCKER]
