---
name: plan-arm-near-bar-measure-losses-add-fallback
description: When one arm lands close to the bar (E250 s1 SEQ 23 vs 28, 5/6 buses legal) and the second arm is unbuilt, spec the next step as loss table + second arm only where the first fails + fallback search for the rest
metadata:
  type: feedback
---
E250 s1: arm F (nested corners) took legal buses 0→5 of 6 and literal SEQUENCE 7→23 of 44 (bar 28); builder skipped arm Z and left the call to me. The check's "of 9" counted 3 singles the planner never treats as buses.

**Why:** building the second arm across the board wastes a step when the first one already works on most buses; the gap is a handful of named stubs plus connections the plan never covered.

**How to apply:** next bead = Part A loss table (which of N unlaid, why, whose copper), Part B second arm only on the failures, Part C the old search finishes the rest with laid copper locked (never drop what the literal lay kept: E214 lesson). Check a bar's denominator against the plan report before reading it. Alternate main/learn by who had the last 2 steps; use bd priority (not deps) to order. See [[plan-hybrid-drops-failed-part-add-fallback]].
