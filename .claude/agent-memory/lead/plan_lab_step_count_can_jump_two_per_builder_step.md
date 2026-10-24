---
name: plan-lab-step-count-can-jump-two-per-builder-step
description: PLAN reading an experiment's steps N/budget → the builder may log 2 lab steps in one builder step (start note + result note); the "spare" step can vanish
metadata:
  type: feedback
---
A builder step can record two `lab.py exp step` entries (one at start, one at the end), so "steps 2/3" may mean one
real builder step. Plan the next step as the experiment's last when the count says so; spec it with a register-or-stop
ending and no "spare" assumption.

**Why:** E067 (PLAN c20261024-050028-c1): budget 3 = build + fix + spare; one builder step (pcb-wbz3) logged 2, so the fix
step became the last one.

**How to apply:** at PLAN, read `lab.py exp show` steps[].cycle; same cycle twice = one builder step. Either write the
next spec as the last (done-when = register or stop with the measured blocker) or extend once with `lab.py exp budget`
and that reason. Related: [[plan-refinement-while-scoring-new-experiment]].
