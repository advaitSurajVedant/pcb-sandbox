---
name: plan-exp-new-tail-hides-created-line-check-list-before-retry
description: lab.py exp new may succeed even when its tailed output shows only the similar list; check exp list before retrying or you get a duplicate
metadata:
  type: feedback
---
`lab.py exp new ... | tail -n 3` printed only the "tried before" list (no error), and I assumed it was refused for lacking --why-new. It had created E089; the retry with --why-new created E090, a duplicate (stopped with a "duplicate" lesson).

**Why:** the "created" line comes before the similar list, so tail cuts it off.
**How to apply:** pipe exp new through `tail -n 12` or run `lab.py exp list | rg <title word>` before any retry. A refusal prints "lab:" with the reason. Also: `directive read` needs both --reading and --plan (re-pass the old reading from `directive show`). Related: [[plan-brief-duplicate-experiment-stop-empty-one]].
