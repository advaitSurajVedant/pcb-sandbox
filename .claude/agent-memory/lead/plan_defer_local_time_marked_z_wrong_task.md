---
name: plan-defer-local-time-marked-z-wrong-task
description: Builder deferred the LAUNCH task (not the read) with local time written as Z; local clock is UTC-7, so the defer was already past and the launch task came back ready
metadata:
  type: feedback
---

At PLAN c20261026-075456-c1 the builder's handoff said "pcb-tn0u deferred to 10:30Z": wrong task (the launch, not the read pcb-xfj7) and local 10:30 written as Z. The machine's local time is UTC-7 (`date -u` 14:55 when the session said 07:55), so 10:30Z was already past: tn0u showed in bd ready again (a wasted builder step), and the read xfj7 would have become ready as soon as tn0u closed, before the job ended.

**Why:** bd defer --until takes UTC; the builder thinks in the session's local clock.

**How to apply:** each PLAN after a launch, check `bd show <read>` has a DEFERRED state and `bd ready -l role:builder` doesn't list the launch task. Fix: close the launch task with the job id, `bd defer <read> --until <local + 7 h>Z`. In launch specs write "defer the READ task to <time> UTC (local + 7 h)". Recurred c20261026-165147 (E149 hkc6): builder wrote "launched 16:50 UTC" (job id e149-20261026-165024 is local time) and didn't defer the read at all, so it was ready 2 h early; `bd update <read> --defer 2026-10-27T01:50:00Z` fixed it. Job ids from gpu-run carry LOCAL time: add 7 h. Related: [[plan-read-ready-at-launch-defer-to-job-end]].
