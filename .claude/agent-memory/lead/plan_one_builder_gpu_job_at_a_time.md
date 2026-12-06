---
name: plan-one-builder-gpu-job-at-a-time
description: tools/gpu-run allows one builder job at a time (exit 75); never plan a side job "beside" a running builder job (E590 12-06)
metadata:
  type: project
---
gpu-run refuses a second builder-role job while one runs (exit 75). E590's bobc rerun was planned "beside" E589's 10 h job and the launch step was spent finding that out.

**Why:** gpu-run is human-owned infrastructure; one job per role.
**How to apply:** queue side jobs after the running job's ETA (defer the launch bead to the ETA in ISO Z, first line = status check of the running job); put launch before the read at job end; don't RFC for a second slot unless the wait blocks a main-bet decision. Related: [[plan-job-eta-from-row-times]].
