---
name: plan-launch-bead-slot-check-first
description: A launch bead chained behind a read bead goes ready even when the read finds the job unfinished and stops; put a gpu-run --status slot check at the top of every launch bead (E485 s4, 11-09)
metadata:
  type: feedback
---
A launch bead that depends on another job's read bead becomes ready as soon as the read closes, and the read
spec says "if not finished, write the heartbeat and stop" so it closes while the slot is still held. gpu-run
then refuses the launch and the step is lost (E465 s3).

**Why:** E485 s4 (pcb-sl14r) chained behind E482 s3 read (pcb-vlizm, deferred to 17:05, job ETA 16:34).

**How to apply:** every launch bead starts "FIRST: tools/gpu-run --status; if any job runs, write it in sN.md and
stop without launching". Also create the read bead at the same PLAN (deferred ETA+30m, deps on the launch) with
the table columns and the decision rule written before the data exists. See [[plan-long-job-defer-read-bead]].
