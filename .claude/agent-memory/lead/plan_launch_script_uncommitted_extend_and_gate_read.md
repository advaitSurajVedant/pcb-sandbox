---
name: plan-launch-script-uncommitted-extend-and-gate-read
description: Builder wrote a new router/ launch script but gpu-run refused (runs only committed code); next PLAN extends budget once, gates the read behind another task
metadata:
  type: feedback
---
When a builder's launch step writes a new router/ script and gpu-run refuses it (gpu-run runs only committed code, the
driver commits after the step), the launch slips one step and the exp budget is usually spent by the 2 step notes.

**Why:** E092 (10-24): dry run OK, launch refused; 2 notes = 2/2 budget. The read task (blocked only by the launch task)
would become ready the instant the launch closes, while the ~25 min job still runs.

**How to apply:** check `git ls-files router/<script>` is in HEAD; `lab.py exp budget E<n> --add 2 --why "..."`;
append the exact launch command to the in-progress task; add `bd dep add <read> <other-bet task>` so a different step
runs while the job runs, and put "if the job still runs, leave open, do <task> instead" in the read's notes. In future
launch specs, tell the builder to write the script in a code step and launch in the next step (see
[[plan-launch-step-pairs-with-other-experiment]]).
