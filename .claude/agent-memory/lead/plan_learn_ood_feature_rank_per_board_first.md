---
name: plan-learn-ood-feature-rank-per-board-first
description: When a diagnose finds a learned model fails on one board because an absolute feature (board size) is out of its training range, retrain on the same data with that feature dropped and per-board ranks before paying for new labels
metadata:
  type: project
---

E183 (10-27): via predictor (E167) AUC 0.34 on Aleste vs crossing count 0.84; board_conns out of train range on 100% of Aleste (train boards <=400 conns, Aleste 1625). Designer label no better. Opened E184: same 167-board data, size features dropped, per-board rank features, held out on Aleste/PSLab/120ch; large-board labels only as the pre-ruled s2 branch if Aleste improves but stays under the crossing count.

**Why:** new labels on big boards cost hours of routing; dropping one feature costs one foreground step and separates "feature" from "data" as the failing part.

**How to apply:** for any learned model failing on a board outside the training size range, the cheap feature test comes first; always gate against the plain crossing-count baseline on held-out boards. Related: [[plan-label-fails-new-label-source-and-scale]].
