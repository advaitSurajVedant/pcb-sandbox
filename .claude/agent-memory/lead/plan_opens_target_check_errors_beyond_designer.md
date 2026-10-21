---
name: plan-opens-target-check-errors-beyond-designer
description: PLAN of an opens-fixing step (finisher, rip-up) — check the target's stored rule errors are the designer's own first, else opens alone can't clean it; and rg the prior-art task's close reason
metadata:
  type: feedback
---
An opens-fixing step's target can only turn clean if its stored rule errors are within the designer's own (clean rule).
pwm-2420's stored route had 47 errors, mppt 8 (step1.json), and no one had checked whether they exceed the designer's.

**Why:** PLAN c20261021-153651-c1 nearly specced bundle moves for pwm on opens alone; also prior art bundle_ripup.py
(pcb-15lw) had never tried pwm ("no time" at 300 s), so stored-route reuse was new evidence, not a repeat.

**How to apply:** put "errors beyond the designer's own?" as PART A of the bead (from eval's own check on the stored
route), and `bd show <prior task> | sed -n '5,14p'` for the close reason before speccing a rebuild. Related:
[[plan-plateau-cluster-check-budget-delta-and-dsn-clearance]].
