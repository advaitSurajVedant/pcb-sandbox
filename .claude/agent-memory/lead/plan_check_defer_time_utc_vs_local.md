---
name: plan-check-defer-time-utc-vs-local
description: PLAN: a read task deferred "to job end" carried a Z time 4 h past the job's local end (pcb-ntwb 19:25Z vs ~15:30Z) — check defer_until against date -u when a read is due
metadata:
  type: feedback
---
When a builder/referee read task is deferred to a job's end, check its defer_until (Z, UTC) against `date -u` and the job's expected end; local is PDT = UTC-7.

**Why:** 2026-10-27 the E176 read (pcb-ntwb) was deferred to 19:25Z for a ~1 h job launched 07:25 PDT (14:25Z): it would have stayed hidden ~4 h after the job ended, stalling the main bet.

**How to apply:** at each PLAN with a deferred read, `bd list -s deferred --json` and fix with `bd update <id> --defer <end>Z`. See [[plan-in-progress-read-job-running-reopen-defer]].
