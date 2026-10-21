---
name: review-designer-own-errors-from-referee-tiers
description: REVIEW check of a builder's "the board's rule errors are all the designer's own" claim — read the Referee's stored row tiers.T3_drc_errors vs T3_all; the builder's own scorer call can fail T0
metadata:
  type: feedback
---
A builder claim "errors are the designer's own" is checked in the Referee's stored row, not the builder's file:
`jq -c 'select(.board|test("<b>")) | .tiers | {T3_drc_errors, T3_all, T2_legal_completion}' runs/eval/<run id>/<suite>/results.jsonl`
(T3_drc_errors = beyond the designer's own; T3_all = every error). Top-level T* keys are null; the tiers sit under `.tiers`.

**Why:** 2026-10-21 pcb-bcw0 step 3: the builder's own scorer call in step3a.json failed T0 ("an e9 rule set without its
designer list (input.designer.json)"), so its claim rested only on the Referee rows (mppt T3 0/T3_all 8, pwm 0/47).

**How to apply:** when a builder's rescoring fails T0 on a copied input, tell the next bead to copy input.designer.json
beside the rule set or to use the Referee's stored rows. Related: [[plan-opens-target-check-errors-beyond-designer]].
