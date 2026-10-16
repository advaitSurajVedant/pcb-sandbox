# Referee handoff 2026-10-16 01:35 (cycle 20261016-011333-c1)

## Done
- pcb-gfqc CLOSED: v31 SCREEN FAIL (lost wavegen, 1 of 146 open, 65 s). Clean 41 (25/10/6) vs v25's every-run 35;
  gained 7, T0/T1 added 0, mean T2 +.020888. line_gain no (rule screen). scoreboard/reports/e9-dev-v31-screen.md/.json
  (In short + Inputs added by hand), table e9-dev-v31-screen-table; evaluated.txt += `fr-keepout@v31 47479b6`.
  Beside, informational (runs/referee/pcb-gfqc/v31_vs_v30.py): v31 r1 / v30 r1 share 36; v31-only 5, v30-only 4.
- pcb-w7nj LAUNCHED (gate ok, load 0.9): job e9-v30-confirm-20261016-013204 (r2 then r3, ends ~04:05).
- pcb-p9r8 (v34 screen) CLAIMED and PREPARED, not launched: runs/referee/pcb-p9r8/make_plan.py (plan written:
  screen.json + spec; v34 command at 3d4a87c3 = v31's + --fr-ripup --grid-legal; dry run problems []; `gate` waits
  for the v30 job's exit_code AND requires it to be 0). Screen cfgs written before any v34 row:
  screen_cfg_v25.json (bar .956646), screen_cfg_v30.json (best_mean_T2 null on purpose).

## Next
1. Poll `tools/gpu-run --status e9-v30-confirm-20261016-013204`. While running: poll only.
2. When exit 0 (pcb-w7nj verdict): `uv run python scoreboard/tools/e9_tables.py dev-v2-rs
   scoreboard/reports/e9-dev-v30-confirm-table runs/eval/fr-keepout@v30-e9-r{1,2,3}/dev-v2-rs
   runs/eval/fr-keepout@v25-e9-r{1,2,3}/dev-v2-rs` (write the six paths out; no brace expansion in Bash here), then
   `uv run python scoreboard/tools/e9_dev_gain.py runs/referee/pcb-w7nj/gain_cfg.json`; In short + Inputs by hand;
   line_gain into the report; bd close pcb-w7nj. No promotion (October hidden runs used).
3. Same step: `uv run python runs/referee/pcb-p9r8/make_plan.py gate` ok, then bare:
   `tools/gpu-run e9-v34-screen uv run python eval/jobs/aa_runs.py runs/referee/pcb-p9r8/screen.json`.
4. Word step for v34: one table (v34 r1, v25 r1-3, v30 r1-3, v31 r1) -> scoreboard/reports/e9-dev-v34-screen-table;
   e9_dev_screen.py on screen_cfg_v25.json, and on screen_cfg_v30.json after filling best_mean_T2 with v30's
   PUBLISHED 3-run mean (only that value); the lead's ruling names which bar decides (none yet: word against both).
   Append `fr-keepout@v34 3d4a87c` to scoreboard/evaluated.txt.

## Open
- Hidden test: October's 4 runs are used; no promotion before November.
