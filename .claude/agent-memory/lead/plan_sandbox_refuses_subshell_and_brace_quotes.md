---
name: plan-sandbox-refuses-subshell-and-brace-quotes
description: Bash checker refuses f=$(ls ...) and python heredoc/-c with {k:...} plus quotes; use rg -o on autopsy JSON; v63 per-board route seconds live in runs/referee/pcb-uvgem/record.json
metadata:
  type: feedback
---
At PLAN (11-07 c161515) three calls were refused: `f=$(ls ...)` ("variable can't be checked") and a python heredoc with a dict comprehension ("brace with quote character").
**Why:** the Bash pre-check blocks these patterns; each refusal costs a call of the ~15.
**How to apply:** read autopsy JSON with `rg -o '"net":"[^"]*"' <file>`; no subshell variables. Champion v63 rows/route times: runs/referee/pcb-uvgem/record.json (job dir runs/jobs/e14-v63-... has only out.log). See [[plan-builder-autopsy-json-trailing-text]].
