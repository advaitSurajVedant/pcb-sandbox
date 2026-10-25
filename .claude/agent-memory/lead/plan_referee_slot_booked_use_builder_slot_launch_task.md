---
name: plan-referee-slot-booked-use-builder-slot-launch-task
description: When the Referee's job slot is booked for hours (release reruns), a diagnose test job goes in the builder's own gpu-run slot via a p0 launch task chained after the code step
metadata:
  type: feedback
---
Each role has its own gpu-run slot (runs/jobs/<id>/role). When the Referee slot is booked for hours (e102 then e13 v40 x3), put a new diagnose's test job in the builder slot: code+dry task (p0) -> launch task (p0, blocked-by, "no exp step, then take your next task") -> read task (p1, blocked-by launch). gpu-run refuses uncommitted router/, so the launch can't be in the code step.

**Why:** E100's job waited on the Referee slot; E103 (2026-10-25) would have waited behind the e13 release reruns for hours.

**How to apply:** check `rg '' runs/jobs/<job>/role` for running jobs before choosing a slot; budget the diagnose at 2 (code+dry, read). Related: [[plan-launch-step-pairs-with-other-experiment]], [[plan-job-ended-rule-clear-lead-reads-and-stops]].
