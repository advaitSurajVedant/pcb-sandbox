---
name: plan-two-half-gate-one-half-strong-directive-go
description: Diagnose GO bar with two halves fails on one (E198 length 1.38x < 2x) while the other is decisive (9/9 blockers vs bar 5) under an owner directive → stop by the check, start the fix exp anyway; pull the board's old lessons into the spec
metadata:
  type: feedback
---
When a diagnose's pre-ruled GO needs two halves and fails on one while the other is decisive, stop the diagnose by its
check (honest record) and start the fix experiment the directive asked for, small budget, citing the strong half.
**Why:** E198 (D013, karabas-nano): 9 of 9 wire-blocked opens had a blocker from a designer group ours split (bar 5),
but side-by-side length was 1.38x (bar 2x). The directive rule says try it with a small budget and let evidence decide.
**How to apply:** `lab.py exp similar` on the fix also surfaces old lessons on the same board: put them in the builder
spec as warnings (E136: Freerouting fought pre-laid copper on karabas-nano, 315 violations → E200 spec says pass ribbons
as fixed wires the way E197 passes stubs). Baseline = the running diagnose's control arm at the same time plan.
Related: [[plan-owner-claim-measured-equal-start-next-idea-diagnose]].
