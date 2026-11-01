---
name: plan-learned-pick-same-evaluator-baseline-and-training-band
description: E309 — learned placement pick looked like 414->237 opens vs the champion, but vs the same-evaluator wire-length pick (v8 e14) it was 251->237; the model trained on 8 small boards while 190/237 opens sit on 5 big boards
metadata:
  type: feedback
---
Judge a learned pick against the nearest baseline scored by the SAME evaluator on the SAME boards, and check whether the
failing boards were in its training set, before claiming a gain.

**Why:** E309 (11-01): joint-search-v9 (learned pick) 237 opens looked like a big drop from joint-search-v5's 414, but v5
was scored at e12; joint-search-v8 (wire-length pick) at e14 had 251 on the same 15 boards. Real gain -14. The model
(E297) trained on E292's 8 small boards; 190 of the 237 opens sit on 5 big boards (bobc, newer-motor, 120-channel,
TMC261, ExG) with no labels. STATUS had already told the owner the drop "may already help".

**How to apply:** at PLAN, for any learned-model result, write the same-evaluator baseline number next to it, and split
the remaining failures by "board in training data or not". If the failures are outside the training band, the next step
is labels in that band (E311: 8 layouts per big board, headroom stop line), not a new model. See
[[plan-own-run-labels-density-first]] and [[plan-judge-variant-against-champion-not-parent]].
