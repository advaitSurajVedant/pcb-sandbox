---
name: plan-self-collision-gate-same-ruler
description: E481 s2 found the bus plan hits itself (KK0/KK2 one centreline after E478's layer move) not the board; fix exp E483 gates on the same checker unchanged + FR load delta, both no-job
metadata:
  type: feedback
---
When a diagnose names a planner self-collision (E481 s2: 63/124 items hit other planned items, 0 pad/edge), the fix exp's step 1 re-runs the SAME checker script unchanged (128 -> 0) and the old hop dry fit; step 2 (no job) the Freerouting load-violation delta (+182 -> <=13); launch only after. Correct earlier owner-facing claims ("collides with the board") in STATUS the same PLAN.
**Why:** E465-E478 chain kept moving failure downstream; a new checker per step hides regressions; a layer move (E478) silently stacked two nets' lanes from E477.
**How to apply:** any plan-geometry fix: done-when = old ruler's number; first bead item = find where the writer sets per-net offset. bd dep add <later> <earlier> (not --deps blocks:<earlier>, that reverses it).
