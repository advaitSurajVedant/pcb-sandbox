---
name: plan-referee-task-waits-on-builder-gate
description: When a version is registered before its builder gate runs, make its referee score bead depend on the gate launch bead (2 gpu slots, full scoring ~7 h)
metadata:
  type: feedback
---
A version waiting for the Referee whose builder 3-run gate hasn't run yet (E429 v66, 11-07): create the referee bead but `bd dep add <referee> <gate-launch>` and write "start only if the gate passes".
**Why:** only 2 gpu slots (PCB_MAX_GPU_JOBS=2); a full 56-board x3 scoring holds one for ~7 h (v64 since 11:37), starving the cheaper gate.
**How to apply:** when both slots are busy, put the no-job write step of another exp at P0 and add "refused launch = not a step" to the launch bead. See [[plan-gate-starved-by-job-slot]].
