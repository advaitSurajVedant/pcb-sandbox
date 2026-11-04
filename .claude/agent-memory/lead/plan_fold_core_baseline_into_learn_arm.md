---
name: plan-fold-core-baseline-into-learn-arm
description: When a core gate passes but no experiment slot is free (E346 P2 .420, 11-04), have the learn step's plain arm on the new plan record the core fix's baseline per board
metadata:
  type: feedback
---
E346 (diagnose) met its .40 gate at 4/3 steps while E327, E329 and E347 held all 3 slots. Stopping a scoring experiment drops its versions, so instead: stop the diagnose with its lesson, point the learn step (E347 SP/CP/LP) at the new plan (P2) and ask it to write the plain arm per board (coverage, side-by-side, clearance errors, seconds) as the core fix's baseline; open the core fix at the next PLAN when the Referee's verdict frees a slot.
**Why:** the builder never waits, the main bet still gets every other step, and the core fix starts with a baseline already measured on the same plan.
**How to apply:** gate met + no slot → reuse the open learn/side step's plain arm as the baseline; don't stop a scoring exp to make room. See [[plan-slot-squeeze-referee-only-exps]].
