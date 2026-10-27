---
name: plan-pick-fact-no-split-run-plain-first
description: When a pre-routing pick between two routers fails because no board fact separates targets from clean boards (E159), stop picking; run the champion first and the alternative only in its leftover time (E160)
metadata:
  type: feedback
---
A per-board pick before routing failed 4 times (E148 parallel, E154 split time, E155 fact mismatch, E159 no fact):
with the right pad count PSLab 11.7 and 120ch 15.7 mm2/conn, but clean boards 74Logic 14.9 and Horticulture 8.2 sit
between/below. With 2 target boards out of 56 any fact rule would be overfit anyway.

**Why:** the information that tells which router a board needs only exists after routing.
**How to apply:** when a pick dry shows a clean board inside the targets' range, stop the pick line; next form runs the
champion first (stop on no progress), the alternative only if opens remain, in the time left, keep the better by
opens after DRC. Step 1 is a no-job log read (champion's last-fall time + alternative's need vs budget) with a
pre-ruled gate. Bash guard: `$VAR` refused, so relinking directives needs a runs/lead script that reads each
directive's current `reading` from lab/directives/D*.json (directive read requires --reading and --plan).
Related: [[plan-split-budget-fails-pick-before-routing]], [[plan-pick-runtime-fact-differs-from-table]].
