---
name: plan-job-ended-early-undefer-fold-small-arms
description: Lead PLAN when a builder job ends before the deferred read/launch time, and a small exp's use test would queue behind others under the one-job-per-role limit
metadata:
  type: feedback
---
When a deferred read/launch was timed to a job's estimated end, check `runs/jobs/<id>/exit_code` and mtimes at PLAN; if the job already ended, undefer both now (E140 ended 16:45Z vs 17:30Z defer, exit 1 with one arm killed in pour).
- `bd undefer <id>` only works on status=deferred; an open task with a future defer date needs `bd update <id> --defer ""`. `--defer` takes `+2h`, not `2026-10-26T18:45`.
- Order in one builder step: launch the queued job first, then the in-step read.
- A small use test (2 boards) behind a long queue: fold its arms into the next not-yet-launched job (E145 arms into E143's launcher), outputs in its own dir; the launch note says so; if the launch already ran, own launcher + p0 launch task.

**Why:** idle job queue and a p0 task waiting on a stale clock wastes a cycle; the one-job limit (RFC pending) makes separate small jobs wait hours.
**How to apply:** every PLAN with a deferred task tied to a job's end. See [[plan-gpu-run-one-job-per-role-queue]].
