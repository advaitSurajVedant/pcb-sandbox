---
name: plan-bd-deps-blocks-direction
description: bd create --deps blocks:<X> makes the NEW task block X (reverse of intent); for "new waits on X" use bd dep add <new> <X>
metadata:
  type: feedback
---

`bd create ... --deps blocks:pcb-r9d5` made the new read task (pcb-hryt) BLOCK the launch task, so the read became
ready and the launch blocked (E125, 2026-10-25). Fixed with `bd dep remove pcb-r9d5 pcb-hryt` then
`bd dep add pcb-hryt pcb-r9d5` (= hryt depends on r9d5).

**Why:** a read task ready before its job exists wastes a builder step; the launch blocked stalls the experiment.
**How to apply:** for a read/score task that waits on a launch, create it without --deps, then `bd dep add <read> <launch>`,
and confirm with `bd ready -l role:builder` that only the launch is ready. Also: a builder may log 2 `exp step` calls for
one task (E125 s1 counted 2/5), so check steps vs budget when planning the remaining steps.
