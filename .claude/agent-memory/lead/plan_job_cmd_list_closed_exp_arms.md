---
name: plan-job-cmd-list-closed-exp-arms
description: Builder wired a 50-min CPU trainer at 2 threads into a job that still ran a closed experiment's 9-worker arm (E317 into e313b_job.py with E311) -> read the job's command list at PLAN, drop closed arms
metadata:
  type: feedback
---
At PLAN, `--dry`/read the next job's command list: every arm must belong to an open experiment, and a CPU trainer needs
its thread count sized to what is free (11-03: e313b_job.py kept E311's `--jobs 9` after E311's verdict; E317 trainer at
`--threads 2` = ~3 h instead of ~50 min).
**Why:** one job slot per role; dead arms slow the live ones (lane-lay clock cap, trainer) and delay every read behind it.
**How to apply:** edit = its own step (gpu-run runs committed code only), launch bead depends on it (`bd dep add <launch> <prep>`).
Early read of a long ceiling run: `tools/autopsy.py partial --input input.kicad_pcb --rules input.kicad_dru routed.kicad_pcb`
in the run dir, ~1 min (Aleste a_FIX stage 05: 88/1077 open vs stop line 160). Related: [[plan-check-launcher-line-before-job-trust]].
