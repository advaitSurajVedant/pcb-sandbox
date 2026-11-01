---
name: plan-slot-held-no-routing-step-first
description: When a spec bundles a no-routing check with a routing run while the role's gpu-run slot is held, the run never happens (E295 s2) - order the no-routing split first, the run in the step after the slot frees
metadata:
  type: feedback
---

E295 s2 spec bundled a toy test + fix + one srambo run while E292's builder job held the builder slot (one job per role, no queue; background runs blocked by the no_bg_runs hook; foreground limit 10 min < srambo 752 s). The run did not happen, and the start + result notes burned the budget (3/3).

**Why:** gpu-run allows one job per role; a second exits 75; nothing queues. A run planned "in background" is not possible.

**How to apply:** at PLAN, check `tools/gpu-run --status <id>` for the role's job. If held, spec a no-routing step (split where the failure happens, fix behind a flag, launcher prepped) and put the run in the step after the job's end time. Extend the budget once by the steps the slot costs. A no-routing part written on a SECOND bead is skipped (E297 Part A, 10-31 17:17: the builder resumed only in_progress pcb-mcgx, launched, stopped) → write the ordered list (1 no-routing, 2 poll/read, 3 launch) in the in_progress bead's notes. Related: [[plan-slot-held-chain-two-jobs]], [[plan-exp-step-note-burns-budget]].
