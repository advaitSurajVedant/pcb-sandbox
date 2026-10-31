---
name: plan-exp-new-prints-similar-but-creates
description: lab.py exp new prints the similar list at the end even when it CREATED the record; re-running it made a duplicate (E262/E263, 10-31)
metadata:
  type: feedback
---
`lab.py exp new` output ends with the similar-experiments list even on success; with `| tail -n 2` I saw only that and re-ran with --why-new, creating E263 as a copy of E262 (stopped as duplicate).
**Why:** the created id is printed above the similar list, which tail cut off.
**How to apply:** after exp new, run `lab.py exp list | rg planned` (or don't tail the output) before re-running; never re-run exp new on a guess.
