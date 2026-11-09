---
name: plan-exp-new-refusal-still-creates
description: lab.py exp new printing "tried before" list may still have created the exp; re-running with --why-new made a duplicate (E479/E480, 11-09); also directive read overwrites reading/plan
metadata:
  type: feedback
---
`lab.py exp new` that prints a "tried before" list is not necessarily a refusal: E479 was created by the first call, the re-run with --why-new created E480 (stopped as duplicate). Also `lab.py directive read D<n> --exp E<m>` replaces reading and plan with whatever is passed.

**Why:** 11-09 PLAN lost a call and an exp id to a duplicate, and nearly left D017 with reading "same as above".

**How to apply:** after `exp new`, run `lab.py exp list | grep <title words>` before retrying; pass --why-new on the first call when similar ones exist. To link a second exp to a directive, repeat the full --reading/--plan text (or link via `exp new --directive`, which links automatically).
