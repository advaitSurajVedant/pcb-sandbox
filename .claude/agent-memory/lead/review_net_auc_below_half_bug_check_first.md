---
name: review-net-auc-below-half-bug-check-first
description: A learned model scoring held-out AUC far below 0.5 (e.g. 0.25) → diagnostics step first (labels, signs, board-level features that flip across boards, overfit); then a fix found by peeking at held-out needs a no-peek re-check
metadata:
  type: feedback
---
When a learning bet's held-out AUC lands far under 0.5 (E060 step 2: 0.251, bar 0.75), treat it as a signal to diagnose, not a dead idea.
**Why:** a model that learned nothing scores ~0.5; 0.25 means something reads inverted on the held-out boards. In E060 my guess
(label mismatch, sign-dropping transform) was WRONG (labels corr 0.92, features all >= 0): the cause was board-level features
(width, clearance, pad count) that flip direction on unseen boards, plus 300 epochs of overfit. Fix: per-connection features
as ratios to the board median, 3 epochs → AUC 0.796, Spearman 0.697 (step 3).
**How to apply:** spec diagnostics without naming one cause (train-board AUC on the test label; single-feature AUCs on
train vs held-out; a logistic baseline; positive counts; board-level vs connection-level features). If the fix's setting was
picked on held-out results, the next step = settings chosen by inner folds of the training boards + one check script over
several board splits, and the Referee reruns that script on split seeds of its own ([[plan-one-job-slot-tiny-net-foreground]]).
**Outcome (E060 step 4):** the no-peek re-check gave AUC 0.45-0.58 — the peeked 0.80 was the whole effect. Then: `exp stop`
with lesson (no Referee task to confirm a builder-reported miss), re-issue `directive done D<n> --result` to correct the owner's
record, and open the learning bet's next exp on MORE BOARDS (designer boards, ~5x) that must beat one-feature baselines.
