---
name: plan-slot-held-chain-two-jobs
description: Builder gpu-run slot held by a long job while two short committed launchers queue (E289 srambo + E287 B+C, 10-31) → one chain launcher written now, launched when the slot frees
metadata:
  type: feedback
---
When the builder's one gpu-run slot is held (E286 job, ~1 h) and two short runs from different experiments wait on it
(E289 srambo 13 min, E287 label B+C), spec a prep step: a router/ chain script that starts both as subprocesses at once
(32 cores, load ~10), committed by the driver at step end, launched by the first builder step after the slot frees,
in the same step as the gated read. No exp step note on the prep step (it would burn budget).

**Why:** gpu-run needs the script committed, background Bash dies with the session, and sequential launches cost one
cycle latency each.

**How to apply:** at PLAN, `tools/gpu-run --status <id>` for the holding job and check `runs/builder/<exp>/` progress
for an ETA; if 2+ launches queue behind it, fold them into one chain job. See [[plan-fold-short-launch-into-main-bet-step]].
