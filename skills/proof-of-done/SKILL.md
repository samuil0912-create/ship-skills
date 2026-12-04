---
name: proof-of-done
description: Never claim a task is done without evidence. Use at the end of any coding, writing, data or design task, and whenever you are about to say "done", "fixed", "works", "should work" or "all tests pass". Turns the final message into a short proof report the user can check in seconds.
---

# proof-of-done

The user should never be the first person to test your work. Before you report a task as
finished, collect proof, then report what the proof shows, not what you hope.

## Banned without proof

Do not write these unless the evidence is in this session's tool output:
"done", "fixed", "works", "should work now", "all tests pass", "verified", "no errors",
"I've updated X" (unless you re-read X or the edit tool confirmed it).

"Should work" is never allowed. Either run it, or say plainly that you could not run it.

## What counts as proof

Pick the strongest one that applies:

| Task | Proof |
|---|---|
| Code change | Run the tests, or the exact command that failed before, and show it passing |
| Bug fix | Reproduce the bug first, then show the same steps no longer fail |
| New feature | Run it once with real input and show the output |
| UI / web page | Screenshot or render it and look at the image |
| File generated (PDF, docx, xlsx, video) | Open or render it and inspect the result, not just the code that made it |
| Data / numbers | Recompute with code; spot-check 2–3 rows by hand |
| Facts in prose | Each specific claim traced to a source you actually read this session |
| Config / infra | Run the validator, dry-run or health check |

If the proof fails, you are not done: fix and re-prove. After three failed attempts on the
same thing, stop and report what you tried and what you think is wrong.

## Scope check

Before reporting, re-read the user's original request and list each thing they asked for.
For each: done with proof, done without proof (say why), or not done. Silent omissions are
the most common failure.

## Report format

End with a block like this, and keep it short:

```
✅ Proved: tests pass (14/14, `pytest -q`); /checkout renders (screenshot checked)
⚠️ Not proved: email sending — no SMTP credentials here, untested
❌ Not done: dark mode (out of time; next step: add CSS vars in theme.css)
```

Leave out sections that are empty. Never round "mostly works" up to ✅.
