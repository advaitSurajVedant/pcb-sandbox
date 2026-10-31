---
name: plan-multi-arm-long-runs-one-job-launcher
description: Arms over ~25 min each (E253 P8000 29 min) can't run foreground, one builder gpu-run job at a time, launch needs router/ = HEAD → spec ONE committed launcher that runs all arms in parallel in one job
metadata:
  type: feedback
---
E253 s1 (10-30): builder built the graft + a one-arm script, then could not route (29 min a run > foreground; script not yet committed). Two arms (H fixed, S movable) then need two separate launches (one builder job per role, 2nd exits 75; and gpu-run refuses once router/ is edited after the launch), so the exp needed +1 step.

**Why:** each long arm costs a full builder step of wall time when arms launch one per step.
**How to apply:** when a spec's arms are long (P8000/Aleste-size boards), step 1 writes ONE launcher under router/ that takes all arm dirs and runs them in parallel (subprocess per arm), committed at step end; step 2's FIRST bare call launches it, the rest of step 2 does the side task. Put "launch first, before any router/ edit" in description line 1. See [[plan-launch-before-read-when-slot-frees]].
