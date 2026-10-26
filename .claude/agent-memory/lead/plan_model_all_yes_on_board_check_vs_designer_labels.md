---
name: plan-model-all-yes-on-board-check-vs-designer-labels
description: Learned model's dry gives 100% one class on a test board whose designer clearly disagrees (E149 120-channel all one-layer vs 285 designer vias; legacy-format re-save) → insert a label check step before the launch
metadata:
  type: feedback
---
When a learn experiment's dry shows a degenerate call on one board (E149: 120-channel 1.0 one-layer share while the designer used 285 vias; features came from a pcbnew re-save of a 2017-format file), don't launch on it as is. Insert a cheap CPU step during the job wait: per board, model vs the designer's own labels (share, accuracy, tpr/tnr at the fixed threshold); fix the feature path if a board is off by >0.25; launch depends on it.

**Why:** a broken input makes the routing run measure the bug, not the model; and the per-board accuracy on unseen dev boards is the held-out use number the card needs anyway.

**How to apply:** when the builder flags "every X above threshold" or a share of 0 or 1 on a board; slot it as the exp's next step while the job slot is busy, `bd dep add <launch> <check>`, keep the threshold fixed.
