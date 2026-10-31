---
name: plan-model-replacing-measurement-check-its-cost
description: Before labelling many boards to train a model that replaces a measured gate (E285 weave gate vs E284 off-run), measure what the model saves (the measurement's time share) and whether the gated feature helps at all
metadata:
  type: feedback
---

A model that only predicts what a cheap measurement already tells you gains runtime, the last item in the
lexicographic order. E285 (learned weave gate) replaces E284's bundle-only Freerouting off-run; s1 showed no plain
rule matches it (best .666, mark-all .625, line .85), so s2 would label ~200 boards.

**Why:** a 200-board labelling job is costly; if the off-run costs a few % of route time and lanes do not help on the
full board (E284 pending), the model has nothing to win.
**How to apply:** in the labeller's dry-run step, report the measurement's time share of the full route; gate the big
label launch on the parent feature's GO (E284). Stop if share < ~5% unless the model could beat the measurement
itself. Related: [[plan-ranker-objective-must-match-metric-unit]], [[plan-learning-headroom-before-training]].
