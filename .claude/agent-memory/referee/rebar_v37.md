---
name: rebar-v37
description: pcb-d5az (10-22): v37 re-bar runs r4-r6 launched under e11 (job rebar-v37-20261022-180717); pre-ruled read.py poll/confirm/final with stop rule
metadata:
  type: project
---
LAUNCHED 10-22 18:07 PDT (cycle 20261022-175937-c1), task deferred. Job rebar-v37-20261022-180717, plan
runs/referee/pcb-d5az/plan.json (release 88a24b80 e11, router cf3c429b, runs fr-keepout@v37-e11-r4..r6).
Read = runs/referee/pcb-d5az/read.py (frozen.sha256): poll -> wait | stop_check | final; confirm = frozen gain_e11.py on a
cfg built from the BAR rows only (gain_v40_bar<N>.json, write once) with 2 reader patches (only_e12_stage; e11 bar runs via
screen_e11.check_e11); final writes scoreboard/reports/e11-rebar-dev-v2-v37 + copies confirm to e11-rebar-confirm-dev-v2-v40.
Stop: stop_check + confirm YES -> `tools/gpu-run --stop <job>` alone, stop.json {"bar_runs": N}, then final.
Control: bar3 confirm = stored v40 verdict field for field.

**Why:** a frozen confirm tool's cfg fields (bar_clean_every, flippers, bar_mean_T2) can be computed from the bar rows
alone, so a new bar size needs no tool edit; e10 check_identity rejects e11 rows, so mixed bars need a dispatch patch.
**How to apply:** a bar mixing releases = patch gain_e11.check_identity by meta evaluator, never edit the tool; run the
old-bar control first. A cfg listing a record file that the job writes later crashes the tool: list it only once it exists.
Related: [[v40-screen]], [[tidy-numbers-step1]].
