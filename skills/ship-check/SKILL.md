---
name: ship-check
description: Pre-launch checklist for a website or web app, with a script that audits the HTML for SEO, social previews, accessibility and broken basics. Use before launching or handing over a site, when the user says "ready to go live?", "check my site", "pre-launch", or after building a landing page or website.
---

# ship-check

Run the automated audit first, then the manual checklist. Report blockers first.

## 1. Automated audit

```bash
python3 scripts/audit.py path/to/index.html        # local file
python3 scripts/audit.py https://example.com        # live page
python3 scripts/audit.py site/ --all                # every .html in a folder
```

It checks, per page: `<title>` and meta description (present, sensible length), `lang`,
viewport, canonical, Open Graph and Twitter tags, favicon, exactly one `<h1>` and heading
order, images without `alt`, links with no text or `href="#"`, empty buttons, form inputs
without labels, mixed content (http on https), inline `console.log`, and placeholder text
like "lorem ipsum" or "TODO". Exit code is 1 if any blocker is found.

Paste the findings into your report; do not re-describe what the script already found.

## 2. Manual checklist

Check what the script can't:

**Works**
- [ ] Every form submits and the owner actually receives it (send a test)
- [ ] Payment / booking flow tested end to end in test mode
- [ ] 404 page exists; old URLs redirect (301) if this replaces a site
- [ ] Works on a real phone, not only desktop dev tools

**Found**
- [ ] `robots.txt` doesn't block the site; staging `noindex` removed
- [ ] `sitemap.xml` exists and is submitted in Google Search Console
- [ ] Social preview looks right (paste the URL in a messenger to see the card)

**Measured**
- [ ] Analytics installed and a test visit shows up
- [ ] Conversion events fire on the real success (thank-you page), not on the button click
- [ ] Ad pixels present only if ads will run, with consent handling where required

**Fast & safe**
- [ ] Images compressed and sized (no 4 MB hero), lazy-loaded below the fold
- [ ] HTTPS everywhere; no secrets or API keys in front-end code
- [ ] Privacy policy and cookie notice if you collect data or use tracking (EU: GDPR)

**Owned**
- [ ] Domain, hosting and analytics are in the client's name or access is handed over
- [ ] Backups or the repo exist somewhere other than one laptop

## 3. Report

```
🚫 Blockers (fix before launch): …
⚠️ Should fix this week: …
✅ Passed: … (one line)
```
