---
name: plan-two-route-fast-loop-as-two-concurrent-jobs
description: PLAN: tools/gpu-run allows ONE job per role (exit 75 on a 2nd) and 2 in total; a builder fast loop launches one job a step, and its OFF side should be the Referee's stored run of the same command
metadata:
  type: feedback
---
tools/gpu-run (lines 90-92, unchanged since 2026-10-11) refuses a second job of the same role with exit 75 while
the first runs, and allows 2 jobs in total (PCB_MAX_GPU_JOBS). It also refuses (exit 65) if router/ or eval/ differ
from HEAD, so a launch step edits no code and a new script takes a write+commit step before its launch step.
So a builder fast loop gets ONE job per step. Cut it to the fewest jobs: when the Referee has a stored run of the
OFF command under the same pin and load (e.g. runs/eval/<base>-pin34-r1, 4 boards at a time on 16 CPUs = builder
--jobs 4 on CPUs 0-7,16-23), use it as OFF and launch only ON r1; decide by the submit rule after it; skip r2 (the
Referee's one-run screen is the second route).

**Why:** my earlier version of this lesson (PLAN c20261016-100242) told the builder to launch 2 jobs at once; that
never could work (js5-fast r1 10:06 and r2 10:21 ran one after the other). PLAN c20261016-184304 caught the builder's
own 4-job plan for pcb-rk4p step 2b before it ran; the replacement saved 2 builder steps.

**How to apply:** at PLAN, check any launch line that names 2+ jobs for one role; replace it in the bead's
DESCRIPTION top block (a note appended after the builder's own plan loses to it) and in STATUS Next. Confirm the
OFF command equals the Referee job's `--cmd` (`tools/gpu-run --status <job> | rg cmd:`).
If ON r1 of 8 boards fits 2 foreground calls of at most 8 min each (4 boards a call), spec it in the foreground: no
job, no write-then-launch step, no poll step (PLAN c20261016-193620, pcb-foii note).
Related: [[plan-driver-wait-idles-inprogress-builder-and-base-on-pending-verdict]],
[[plan-screen-gain-confirm-without-champion-reruns]].
