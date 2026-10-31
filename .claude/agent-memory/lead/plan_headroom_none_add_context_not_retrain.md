---
name: plan-headroom-none-add-context-not-retrain
description: Headroom table found no signal in local inputs (E280, 641 designer boards, binned never beat rule on 3 via/layer choices) → next step adds pre-route context inputs per layer + small learner (E281), not a model
metadata:
  type: feedback
---

When a learning headroom check says DECISION none (E280: via-near-pin 15162 labels, rule .122 vs binned .131;
bundle layer .333/.335; group layer change .254/.270), don't train anyway and don't park the directive (D006).
The next step changes the INPUTS, not the learner alone: add what is in the way per layer, known before routing
(crossing bundles, other nets' pads/keep-outs in the corridor, planes) — what VLSI layer assignment uses first —
plus a small learner (logistic, MLP) next to rule and binned, in board folds. No routed copper as input (leak).

**Why:** D006 asks what information to add to each example; local shape alone carried none. Held-out boards gave
only 17/33 labels for rows 2-3, so board-fold CV with a label floor (>=800) is the decision basis.

**How to apply:** decision line names the fallback before the run (else: value net on our own runs' partial score),
so a second "none" moves the learning bet instead of a third headroom check. Side finding worth reusing in the via
plan: "no via within 3 mm of a bus pin row" is right 88% on designers' boards; we put 68 there vs their 32.
Related: [[plan-learning-headroom-before-training]].
