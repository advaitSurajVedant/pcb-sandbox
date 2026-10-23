---
name: review-core-registered-below-share-bar
description: REVIEW when a core version registers on its "none lost" rule but its coverage share falls under the pre-ruled milestone share
metadata:
  type: feedback
---
A version registered by its spec's rule ("none of the run boards lost") stands even when its coverage share
(core-made connections) falls under the milestone's pre-ruled share (bcvs step 5: 66% vs 4 in 5, 2026-10-23).
Count the step, sum the table's found/made and the hand-off reasons yourself, and write in STATUS that the
screen will likely still miss the milestone unless unrun boards lift it.

**Why:** the fix that saved clean boards (frees_room: drop the lanes on a path) traded share for clean; the two
clauses pull against each other, so the next step's lever must aim at share with clean held.

**How to apply:** the next step's spec = narrower version of the same fix (drop only the lanes nearest the
boxed pad), register v(N+1) only with share >= bar AND none lost. Related: [[review-milestone-trivially-met-by-fallback-add-coverage-share]].
