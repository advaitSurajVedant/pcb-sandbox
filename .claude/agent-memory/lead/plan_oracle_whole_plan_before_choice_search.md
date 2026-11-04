---
name: plan-oracle-whole-plan-before-choice-search
description: Searching plan choices one at a time (E335 layer/order, E336 run length) each hit the same lay cap (coverage 0.25); oracle the designer's whole plan through the lay first (E337)
metadata:
  type: feedback
---
Before a learn experiment searches one plan choice (layer, order, run length, via rows), run the oracle that hands
the lay the designer's WHOLE plan (path, layer per stretch, via rows) and measure lay-alone coverage.
**Why:** E335 (8 layer/order variants) and E336 (5 run-length options) each spent a step and both read coverage
0.25 everywhere: the lay itself caps every choice (E336: unlaid buses find no path out of the pin field on either
layer, so the via-row option never fired). Two steps spent finding the same ceiling one lever at a time.
**How to apply:** at a new plan-learning idea, ask "does the lay keep more with the designer's own full plan?"
first (one step, lay alone). O ~ default → the lay is the failing part: core experiment, not learning.
Related: [[plan-learn-search-levers-vs-dominant-loss]], [[plan-learn-pick-already-best-oracle-gate]].
