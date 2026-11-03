---
name: plan-binned-majority-empty-at-low-base-rate
description: A binned-majority headroom table is empty by construction when the label is rare (E316 via rows 14%: F1 .119 even on train) — spec a threshold tuned on train or a balanced model, with board folds
metadata:
  type: feedback
---
A binned-MAJORITY headroom check (the one in [[plan-learning-headroom-before-training]]) says "no" in nearly every bin when
the positive label is rare, so its F1 is near zero whatever the features hold. E316 (11-03): via rows on 14% of
designer bundles; binned majority F1 0.118 held, 0.119 on TRAIN, against the plain rule's 0.394. The stop line hit only
because of the check.

**Why:** a check that can't pass wastes a learning step and stops an idea without evidence (same family as
[[plan-spread-check-empty-by-construction]]).

**How to apply:** when a learn spec has a rare label (base rate under ~30%), ask for binned RATE with the threshold
tuned on train, or a class-balanced logistic model, and grouped-by-board folds (few held positives: E316 had 30). Read
the train score of the stand-in at PLAN: if train is as low as held, the check is blind; redo it once with the same line.
