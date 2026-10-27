---
name: plan-in-progress-read-job-running-reopen-defer
description: Builder's claimed (in_progress) read task whose job still runs blocks the main bet, since builders take in_progress first; set it open + defer to job end in Z
metadata:
  type: feedback
---
When a builder read task is in_progress but its gpu-run job still runs (E153 pcb-2oi0, job ~58 min like E149's), the builder
starts its next step on that task and idles. Set it `--status open --defer <end>Z` (end = start + a like job's run time from
runs/jobs/<id>/ mtimes; local = UTC-7) with --append-notes, and give the main bet's no-job code+dry task p0 so it runs now.
Chain the main bet's launch (deferred to the same Z) after the code task: one builder job slot (gpu-run still 1 per role).

**Why:** 10-26 c214204: E155 code + dry could run while E153's job held the only builder slot.
**How to apply:** at every PLAN, check `bd list -s in_progress` against `tools/gpu-run --status`. See [[plan-gpu-run-one-job-per-role-queue]].
