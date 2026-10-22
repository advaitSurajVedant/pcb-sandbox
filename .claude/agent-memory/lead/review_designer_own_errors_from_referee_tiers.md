---
name: review-designer-own-errors-from-referee-tiers
description: REVIEW: designer-own errors = Referee row tiers.T3_drc_errors vs T3_all; opens = tiers.detail.unconnected_legal; builder rescoring can fail T0; a router self-check gate on the raw DRC count skips Referee-clean boards
metadata:
  type: feedback
---
A builder claim "errors are the designer's own" is checked in the Referee's stored row, not the builder's file:
`jq -c 'select(.board|test("<b>")) | .tiers | {T3_drc_errors, T3_all, T2_legal_completion}' runs/eval/<run id>/<suite>/results.jsonl`
(T3_drc_errors = beyond the designer's own; T3_all = every error). Top-level T* keys are null; the tiers sit under `.tiers`.
Opens per board = `.tiers.detail.unconnected_legal` (required connections = `.tiers.detail.required`); unclean =
`select(.tiers.clean_pass|not)`. The e10 table json (scoreboard/reports/e10-table-*.json) has no per-board rows: list the
close boards from results.jsonl in one jq call (REVIEW c20261021-170359-c1). The screen report's "opens bar/cand"
column is NOT unconnected_legal: mppt-2420 v37 r1 reads 9 there, unconnected_legal 1 (one island = several required
joins; PLAN c20261021-204058-c1). Per-board rows live in runs/eval/<run>/<suite>/<board>/results.jsonl (no top-level file).

**Why:** 2026-10-21 pcb-bcw0 step 3: the builder's own scorer call in step3a.json failed T0 ("an e9 rule set without its
designer list (input.designer.json)"), so its claim rested only on the Referee rows (mppt T3 0/T3_all 8, pwm 0/47).

**How to apply:** when a builder's rescoring fails T0 on a copied input, tell the next bead to copy input.designer.json
beside the rule set or to use the Referee's stored rows. Related: [[plan-opens-target-check-errors-beyond-designer]].

Second case (REVIEW c20261022-030943-c1, tidy-small step 5): a router switch gated on its own check "(0,0,0)" (raw DRC
count) skipped 11 of 26 small boards the Referee reads clean (third number 1-84 = designer-own errors), 4 of 8 targets.
Peek: `rg -o '<switch>: \{"pads": [0-9]+, "first": \[[0-9, ]+\], "skipped"' <job out dir> -g run.log`. Fix = gate on
opens 0 + shorts 0 and "errors <= first pass's"; the park clause waits for the fixed-gate rerun on the skipped boards.
