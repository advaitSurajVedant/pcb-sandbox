---
name: plan-dry-label-sparse-prerule-pick-and-fallback
description: Learn exp dry shows its positive label is rare (E167 open_via 8 on 3 boards, ~400 projected vs 1000 gate) → before the data run, widen the board pick toward target-size boards and pre-rule a denser fallback label
metadata:
  type: feedback
---
When a learn experiment's small dry shows its label will miss the data gate (E167: 8 open-via rows on 3 training
boards of 100-400 connections; 150 boards project ~400 vs the 1000 gate), fix it before the launch, in the task notes:
(1) widen the pick toward the target boards' size (150-1500 connections, cap the projected hours at the job's limit);
(2) pre-rule a denser fallback label that serves the same use (needs-a-via = routed-with-via + open-via), else stop.
**Why:** past learn exps (E060 42 boards, E164/E165 sparse labels) failed their gate only after the full run; a rule
set after seeing the data reads as fitting.
**How to apply:** at the PLAN after any learn dry, project the gate count from the dry's label counts; if under, write
pick + fallback into the launch and read tasks (lab.py has no edit for --check). See [[plan-label-fails-new-label-source-and-scale]].
