---
name: plan-slot-frees-main-launch-before-side-read
description: PLAN rule when a side bet's job holds the builder's one job slot and the main bet's next step is a launch — order launch before the side read
metadata:
  type: feedback
---
When the builder's only job slot is held by a side bet's job (E076 route17p) and the main bet's next step is a job launch (E082 bus arm), put the main launch BEFORE the side bet's read: `bd dep remove <launch> <read>`, `bd dep add <read> <launch>`. The launch task gets STEP 0: "gpu-run --status <job> alone; still running -> note, no step logged, do <third exp's foreground task> instead".

**Why:** the old order (read, then launch) left the slot idle during the read step and gave the main bet 2 non-main steps in a row; the read's output stays on disk, so reading it one step later costs nothing. Estimate the job's end from the previous similar job's dir times (`ls -la --time-style=+%H:%M runs/jobs/<id>/`: cmd.txt → exit_code; route17b took 39 min).

**How to apply:** any PLAN where two tasks compete for one role's job slot. Related: [[plan-main-bet-job-running-learn-step-first-read-blocked]], [[plan-launch-step-pairs-with-other-experiment]].
