---
name: review-net-auc-below-half-bug-check-first
description: A learned model scoring held-out AUC far below 0.5 (e.g. 0.25 ≈ 1 - bar) means a flipped/mismatched label or transform; next step = diagnostics + bug fix, not retune or stop
metadata:
  type: feedback
---
When a learning bet's held-out AUC lands far under 0.5 (E060 step 2: 0.251, bar 0.75), treat it as a bug signal, not a dead idea.
**Why:** a model that learned nothing scores ~0.5; 0.25 means it learned the signal inverted. E060's train.py trained on
`ver_open/ver_n` (all router versions) but tested on `champ_open > 0`, and applied `log1p(abs(X))` (drops signs).
**How to apply:** spec the next step as diagnostics first (train-board AUC on the test label; held-out AUC of the training
target vs the test label; single-feature AUCs; a logistic baseline; positive counts), then label/sign fixes counted as
bug fixes, at most one tuning change, 5 seeds. Foreground on CPU if the net is tiny ([[plan-one-job-slot-tiny-net-foreground]]).
