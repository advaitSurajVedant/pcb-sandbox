---
name: plan-bd-desc-ampersand-blocked
description: A bare "&" inside a bd create -d text trips the no-background-run hook and the whole command is refused (11-06, E399 bead)
metadata:
  type: feedback
---
Never put a bare "&" in a bead's -d text (e.g. quoting code like `zn & nets`); write "and".
**Why:** .claude/hooks/no_bg_runs.py reads "&" as a background run and blocks the whole bd create (cost one call on 11-06).
**How to apply:** when quoting code in a spec, paraphrase operators; same for "&&"-free one-liners.
