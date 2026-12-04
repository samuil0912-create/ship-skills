# ship-skills

Three Agent Skills for Claude Code (and any agent that reads `SKILL.md`) that close the gap
between "the agent says it's done" and "it's actually ready to ship".

| Skill | What it does |
|---|---|
| [`proof-of-done`](skills/proof-of-done/SKILL.md) | Bans "done", "fixed" and "should work" without evidence. Ends every task with a short proof report: what was proved, what wasn't, what's missing. |
| [`ship-check`](skills/ship-check/SKILL.md) | Pre-launch checklist for websites, plus a zero-dependency script that audits HTML for SEO, social previews, accessibility, mixed content, dead `#` links and leftover TODOs. |
| [`landing-roast`](skills/landing-roast/SKILL.md) | Honest conversion review of a landing page: 10-point score, top 3 fixes with the copy rewritten, quick wins and the first A/B test to run. |

## Install

Claude Code:

```bash
git clone https://github.com/samuil0912-create/ship-skills
cp -r ship-skills/skills/* ~/.claude/skills/
```

Or copy a single skill folder into `~/.claude/skills/` (personal) or `.claude/skills/` (one project).
On claude.ai, upload a skill folder as a zip in Settings → Capabilities → Skills.

## ship-check audit script

Works on its own, no install, Python 3.9+:

```bash
python3 skills/ship-check/scripts/audit.py https://yoursite.com
python3 skills/ship-check/scripts/audit.py dist/ --all
python3 skills/ship-check/scripts/audit.py index.html --json
```

```
== demo/index.html
  🚫 missing meta description
  🚫 missing <meta name=viewport> (page will be tiny on phones)
  🚫 1 links point to '#' or nowhere (unfinished?)
  🚫 placeholder text found: 'TODO'
  ⚠️  missing og:image (link previews in messengers/social will be bare)
  ...
4 blocker(s), 9 warning(s) in 1 page(s)
```

Exits with code 1 when there are blockers, so it can run in CI before deploy.

## Why these three

The most-installed skills today make agents ask before building (grill-me) and work
test-first (tdd). These cover the other end: proving the work is finished, and checking a
site before real users and paid traffic hit it.

## Contributing

Issues and PRs welcome: new audit checks (with a test in `tests/`), better checklist items,
or examples of pages the roast got wrong.

## License

MIT
