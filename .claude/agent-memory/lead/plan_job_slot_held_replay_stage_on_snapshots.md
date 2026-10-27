---
name: plan-job-slot-held-replay-stage-on-snapshots
description: A stage fix waits for gpu-run's one builder slot behind a long main-bet job (E156 legalize vs E161 ~3.5 h) -> foreground replay of that stage on stored PCB_STAGES snapshots, full launch deferred to the job end
metadata:
  type: project
---

When a fix to one post-router stage (E156: legalize deletes only bad segments) can't launch because gpu-run allows one
job per role (tools/gpu-run line ~145, still true after the accepted two-jobs RFC: MAX_JOBS=2 total, 1 per role) and the
main bet's job holds the slot for hours, don't let it sit: spec a foreground replay of just that stage on stored
post-Freerouting snapshots (runs/**/<board>/stages from earlier v40 e13 runs), old vs switch side by side, each under
8 min, with a pre-ruled GO/STOP on the stage's own number (opens after that stage). Create the full-run launch as a p0
task deferred to the job's end in UTC Z, dep on the replay task.

**Why:** 2026-10-27 c001424: E156's code sat done for several cycles because E160/E161 took the slot; the replay
measures exactly the part changed in minutes.

**How to apply:** any stage-local fix (legalize, reroute, prune) blocked on the job slot. Not for changes that act
before Freerouting (they need a full run). Related: [[plan-gpu-run-one-job-per-role-queue]].
