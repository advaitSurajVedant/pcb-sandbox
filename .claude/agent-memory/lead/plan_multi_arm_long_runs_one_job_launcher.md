---
name: plan-multi-arm-long-runs-one-job-launcher
description: Arms over ~25 min each (E253 P8000 29 min) can't run foreground, one builder gpu-run job at a time, launch needs router/ = HEAD → spec ONE committed launcher that runs all arms in parallel in one job
metadata:
  type: feedback
---
E253 s1 (10-30): builder built the graft + a one-arm script, then could not route (29 min a run > foreground; script not yet committed). Two arms (H fixed, S movable) then need two separate launches (one builder job per role, 2nd exits 75; and gpu-run refuses once router/ is edited after the launch), so the exp needed +1 step.

**Why:** each long arm costs a full builder step of wall time when arms launch one per step.
**How to apply:** when a spec's arms are long (P8000/Aleste-size boards), step 1 writes ONE launcher under router/ that takes all arm dirs and runs them in parallel (subprocess per arm), committed at step end; step 2's FIRST bare call launches it, the rest of step 2 does the side task. Put "launch first, before any router/ edit" in description line 1. See [[plan-launch-before-read-when-slot-frees]].
Again 10-31 (E284 s3 lost): MY bead named scripts/e284_launch.py; gpu-run refuses launchers outside router/ or eval/ and uncommitted ones, so the launch step only copied the file. Never put a launcher path under scripts/ in a spec; write "router/<exp>_launch.py, committed at the step that writes it".
Again 10-31 (E292): I gave a build+launch+read diagnose budget 2; the build step can never launch (commit lands at step end), so it needed +1. Budget any new-job experiment as build (1) + launch-first beside other work (2) + read (3).
Again 10-31 17:44 (E298/E297 chain, pcb-loln): my P0 bead said "fix launcher, write chain script, launch it" in one step; gpu-run refused (router/ uncommitted), a cycle lost. A step that EDITS router/ can never launch from it. Spec stop/edit in step N, launch as the first call of step N+1 (title says "launch first").
Checked 10-30 17:30: the owner ACCEPTED two builder jobs (RFC 2026-10-26-two-builder-jobs) but tools/gpu-run line 145 still refuses a 2nd per role, and MAX_JOBS=2 in all (a Referee scoring job + 1 builder job fill it) — don't plan on two builder jobs until both change; load was only 2 of 32 cores.
Again 10-31 18:04 (E298 r2, pcb-0atj, 4th time): my bead title was "Build and launch round 2" in one step; gpu-run refused. Fix used: launch as the first call of the next step and do NOT log an exp step for it (it completes the blocked build+launch step), so the read stays inside budget. RULE: no bead title may contain both "build" and "launch".
