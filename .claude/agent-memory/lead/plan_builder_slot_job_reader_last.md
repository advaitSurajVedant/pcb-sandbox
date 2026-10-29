---
name: plan-builder-slot-job-reader-last
description: A builder gpu-run job (E210 fast loop, ~3 h) holds the one builder slot while the main bet needs a full-route launch → put the job's reader task last in the queue, make the main bet ready the launch and fire it only if the job finished
metadata:
  type: feedback
---
When a builder job (e.g. the E210 fast loop, 9 boards at e14 budgets, ~3 h) holds the only builder gpu-run slot and the main bet's next step wants a full-route job, the launch cannot happen in that step (gpu-run refuses a 2nd job per role).

**Why:** 10-29 PLAN c143855: E214's P1 passed on count, full karabas route was next, but fastloop-v40-20261029-132835 held the slot; its reader task (a6gl) would also read only partial boards if run now.

**How to apply:** order main-bet fix step → side step → the job's reader task (bd deps), so the job finishes before it is read; the main-bet spec readies the launch (module, smoke under 600 s) and launches only if `tools/gpu-run --status <id>` says finished, else puts the command in the handoff for the follow-on exp. See [[plan-foreground-spec-check-route-runtime]], [[plan-sequential-arms-job-pool-and-chain-slot]].

Follow-up 10-29 15:25 (E216 f55a): slot job still running at PLAN → defer the launch bead +1h past the job's expected end (bd defer is Z; local = UTC-7), note "still running → leave open, take next ready", make the reader depend on the launch and have the launch session take the reader too (launch alone is not a step). The only ready task then is the side diagnose, so no step is lost.
