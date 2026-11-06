---
name: plan-gate-on-end-result-not-tool-count
description: Window put-back gated 6 exps on Freerouting's start count (7/12) while the harness's merged-board rows showed whole 9/9 x3 all along (E401, 11-06)
metadata:
  type: feedback
---
Gate a harness on its end result (merged whole board: new opens, new DRC, score), not on an intermediate tool reading.
**Why:** E385-E400 chased Freerouting's start-unrouted count on clipped windows; the same row files already had whole=True, left_open 0 and section score within .03 for every identity run. Six diagnose steps spent on a symptom that did not matter.
**How to apply:** before another diagnose on a "misread", tabulate the existing rows' final-outcome fields (whole/left_open/new_drc/score) at PLAN; if the end result is fine, move on to the real test.
