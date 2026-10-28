---
name: plan-leftover-labels-sparse-big-boards-per-board-label
description: Per-connection learn labels from the plain router's leftover opens are near-empty on big training boards (E184: 150 of 5767, 142 from one board) → switch to a per-board label with a spread gate first (E185 via cost)
metadata:
  type: feedback
---
When a learn experiment needs more data on big boards, don't add big boards to a label made of the plain router's leftovers: it leaves few opens there, so labels stay sparse (E184: 6 boards 830-1000+ conns gave 150 via-open labels, 142 from logicbone; Aleste AUC 0.78 vs crossing 0.84). Learn 32 in a row without gain at that point.

**Why:** the label source, not the model or features, was the limit; per-connection ranking uses also failed 5x (E145/149/153/177/180).

**How to apply:** pick a label every board yields (e.g. per-board best setting by partial score: E185 via cost at 4 values), and pre-rule a spread gate as step 1 (no spread → stop before training). Pin builder jobs to cpus 0-7,16-23 beside the Referee's. Related: [[plan-label-fails-new-label-source-and-scale]].
