---
name: plan-check-learned-label-is-not-a-formula
description: Before speccing a learned head (order, priority), read how its label is computed; a label that is a formula of the input geometry is not worth a network
metadata:
  type: feedback
---
Before ordering "train the X head", rg the labeller for how the label is made. If it is a formula of features the
model already sees (grouping model step 1: conn_order = rank by distance to the board centre inside a group,
router/learn/label_pairs.py:189-194), a network only relearns the formula: drop the head and use the formula or
program.md's rule directly; a learned version waits for a real signal (e.g. which order lets the router finish).

**Why:** PLAN c20261016-170920 nearly specced an order head on that proxy for pcb-3mqp; the REVIEW's "train the
order head" line came from the step-1 summary, which didn't say how the label was made.
**How to apply:** one `rg -n "<label name>" <labeller>` before any learned-head spec; write the reason in the
ledger cell. Related: [[plan-check-lever-evidence-on-base-version-runs]].
