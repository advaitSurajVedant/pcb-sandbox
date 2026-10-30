---
name: plan-one-board-anomaly-check-all-boards-first
description: A cause seen on one board (P8000 PA bus crosses itself 7x) did not generalize (E232 all 10 boards 1606 vs designer 1563) -> 1-step cross-board count before planning a general fix
metadata:
  type: feedback
---

A cause found while building a test on one board can be that board's quirk. E229 step 5 found our P8000 PA bus
crosses itself 7+ times where the designer's has 0; E232 (1 builder step, measure only) counted it on all 10
unclean boards: ours 1606 vs designer 1563, 9% of bundle vias near a crossing. Only P8000 (62 vs 0) and PSLab (5 vs 0).

**Why:** planning "lay every bundle in pin order" as the core's next general fix would have spent 3-6 steps on a
P8000-only effect.
**How to apply:** when a one-board finding suggests a general core fix, spend one diagnose step (it doesn't take an
exp slot) counting it on all unclean boards with a written 2-part bar (ratio vs designer AND share of vias/opens at
it) before opening the fix exp; if it fails, scope the fix to the boards that pass. See
[[plan-swap-price-confounded-add-hole-control]].
