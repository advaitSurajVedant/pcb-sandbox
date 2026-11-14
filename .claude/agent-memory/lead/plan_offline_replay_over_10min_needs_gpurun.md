---
name: plan-offline-replay-over-10min-needs-gpurun
description: An "offline, no job" builder step longer than 10 min can't run (foreground cap, no background) — spec it as gpu-run with CPU pinning off the Referee's cores (E536 replay lost a step)
metadata:
  type: feedback
---
A builder step I called "offline, no big job" (E536 e190 replay, ~33 min) came back written-not-run: the foreground
cap is 10 min, background runs are blocked, and only tools/gpu-run (committed code under router/) runs longer.
**Why:** my bead said "don't use gpu-run" to protect the Referee job, which left no legal way to run it; one step lost.
**How to apply:** for any offline step > 10 min, write in the bead: script under router/, pin CPUs off the Referee's
(8-11,24-27 on e14), launch with tools/gpu-run (one job per role), read in the next step; count 2 steps in the budget.
Related: [[plan-rig-runs-hit-clock-check-load]].
