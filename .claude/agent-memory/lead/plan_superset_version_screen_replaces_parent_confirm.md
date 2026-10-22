---
name: plan-superset-version-screen-replaces-parent-confirm
description: PLAN while v(N)'s screen is pending and v(N+1) = v(N) + an opt-in lever inert where attempt 1 is clean -> pre-create v(N+1)'s screen that replaces v(N)'s confirm on GAIN; dep-removal recipe on the parent bead; runtime guard for time-left levers
metadata:
  type: feedback
---
If the next version keeps the pending version's whole path (its lever acts only where attempt 1 is unclean), pre-create its
screen task now with deps on the build task AND the parent's screen task, and pre-rule: parent GAIN + child registered ->
the child's screen runs INSTEAD of the parent's 2 confirm runs (its 3 runs decide both levers). Because the parent task
stays open for confirms, write on the parent: `bd dep remove <child> <parent>; bd update <child> --status in_progress;
defer parent`. Child word: carriers = both levers' target boards; a loss excused only where neither lever acted.

**Why:** PLAN c20261022-051641 (v40 retry on v39 pour; pcb-16b5 / pcb-50m7): saves about 3.7 h of confirm runs.
A "retry in the time left" lever also lets unclean boards run to their whole budget: add a submit-rule runtime guard
(call over budget + 30 s fails; the suite caps a board at 600 s and a capped board is lost).

Shortcut (PLAN c20261022-073724-c1): when the parent's job has ENDED and BOTH parent words launch the child's screen,
launch the child first (dep removed, child in_progress P0) and put the parent's word one step later (open P1, no dep):
the CPUs don't idle a step for a read that changes nothing about the launch. Check at REVIEW that it worked.

**How to apply:** check `bd ready -l role:referee` is empty after creating (the deps hold it). Related:
[[plan-conditional-screen-task-for-maybe-registered-version]], [[plan-flipper-boards-early-finish-retry-lever]].
