---
name: plan-launch-before-read-when-slot-frees
description: When one job's end gates both the next launch (main bet) and that job's read, order launch first (read depends on launch), defer the launch to the job ETA, and fill idle builder steps with a 1-step diagnose for the main bet
metadata:
  type: feedback
---

When a running gpu-run job (E228 e228use) gates both the main bet's launch (E229 n1mx) and its own read (hv9y), put the
launch first: `bd dep remove <launch> <read>`, `bd dep add <read> <launch>`, `bd update <launch> --defer +1h` (job ETA).
The slot then refills the moment the job ends; the read can wait one step.

**Why:** 10-30 c041517: the old order (read -> launch) left the one builder slot idle for a whole step after e228use
ended, and the main bet got 1 builder step in 3.

**How to apply:** while the slot is held, give the main bet a no-slot step: a diagnose (doesn't count in the 3-cap,
budget 1) that measures a finding the last build surfaced (E232: bundle self-crossings, from E229's "PA path crosses
itself >=7 times"). Make it p0 so it goes before a p1 side build. Related: [[plan-deferred-reads-job-ended-early]],
[[plan-job-task-in-progress-blocks-main-bet-dep]].
