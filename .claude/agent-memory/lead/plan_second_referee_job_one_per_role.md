---
name: plan-second-referee-job-one-per-role
description: Planned a 2nd Referee job (e190 r1 "after 01:00Z") while the Referee's 11 h job ran; gpu-run allows one job per role (max 2 total) → own task deferred to the running job's end
metadata:
  type: feedback
---

PLAN c20261028-122703 put "e190 r1 own job after e194data ends 01:00Z" in the Referee's in-progress launch task while
the Referee's e14-v40r2x-v55r1 job (11 h) was running. tools/gpu-run refuses a second job of the same role
("one per role"; PCB_MAX_GPU_JOBS default 2 in all). Caught at the next PLAN (10-28 22:35Z): pcb-yau8 closed, new
Referee task pcb-epsr deferred to the running job's end (06:40Z), with "+ v55 r2 in the same two_runs job if v55 passes".

**Why:** freed cores (builder's data job ending) don't free a Referee slot; the plan would have idled 5+ h and the
Referee would have hit a refusal.
**How to apply:** before planning any job launch, list running jobs by role (`tools/gpu-run --status`, cat
runs/jobs/<id>/role). A second Referee run goes into the SAME two_runs job (third plan file, disjoint cpus) or waits
for the job's end. Use the idle builder time on light, 1-thread prep of the next step (E194 model script on partial labels).
Related: [[plan-slot-held-reuse-proven-engine-new-file]], [[plan-launch-task-part-b-skipped-own-task]].
