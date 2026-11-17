---
name: plan-predictor-failed-try-post-hoc-pick
description: Two pre-routing via-price predictors failed (E563 crossings, E564 density 6/11) → post-hoc pick of both prices with a best-of-two-same-price control (E565); exp new flags are --title/--hypothesis, not --idea
metadata:
  type: feedback
---
When rules read before routing fail to pick a setting per board, test picking after routing (route both, keep fewer legal opens), but only against an equal-cost control (best of two runs at the old setting), else run noise passes as a setting gain (E185 labels were noise).
**Why:** E563/E564 failed; paired Referee runs (runs/eval/fr-keepout@v71/v72-e14-{t1,t2,t3,q1}) already exist, so the test is offline and free.
**How to apply:** pre-register "< 6 shared boards → stop" and the directive-done branch; step 2 must be sequential in the time budget with a DRC pick rules_from=input. `lab.py exp new` takes --title/--hypothesis/--change/--check (no --idea).
