# Referee handoff 2026-10-16 00:25 (cycle 20261016-000437-c1)

## Done
- pcb-gfqc (v31 screen): POLL only. Job e9-v31-screen-20261015-235817 running (14 of 56 board folders at 00:23 in
  runs/wt/e9-v31-screen/runs/eval/fr-keepout@v31-e9-r1/dev-v2-rs; ends ~01:20). Screen cfg written before any v31 row:
  runs/referee/pcb-gfqc/screen_cfg.json (watch v31's 5 builder targets, v25's 6 open-only, v30's 5 screen gains).
- pcb-w7nj (v30 confirm) PREPARED, in_progress, NOT launched (lead: launch in the step that publishes v31's word):
  runs/referee/pcb-w7nj/make_confirm.py (plan written: confirm.json + specs r2,r3; `gate` checks guard, clean tree,
  r1 present, r2/r3 absent, v31 job's exit_code); aa_runs --dry-run problems [].
- NEW verdict tool scoreboard/tools/e9_dev_gain.py CFG (3 runs vs 3; rules in docstring written before r2/r3 exist;
  same definitions as e9_dev_screen.py; no 4th run). A/A control runs/referee/pcb-w7nj/control_cfg.json: 35 vs 35,
  verdict no, change 0. Tests scoreboard/tests/test_e9_dev_gain.py (4 pass). Verdict cfg runs/referee/pcb-w7nj/gain_cfg.json.

## Next (one step, when the v31 job has exit 0)
1. `uv run python scoreboard/tools/e9_tables.py dev-v2-rs scoreboard/reports/e9-dev-v31-screen-table
   runs/eval/fr-keepout@v31-e9-r1/dev-v2-rs runs/eval/fr-keepout@v25-e9-r1/dev-v2-rs
   runs/eval/fr-keepout@v25-e9-r2/dev-v2-rs runs/eval/fr-keepout@v25-e9-r3/dev-v2-rs`
2. `uv run python scoreboard/tools/e9_dev_screen.py runs/referee/pcb-gfqc/screen_cfg.json`; add In short + Inputs by
   hand; v31 vs v30 beside (watch group); append `fr-keepout@v31 47479b6e` to scoreboard/evaluated.txt; close pcb-gfqc.
3. `uv run python runs/referee/pcb-w7nj/make_confirm.py gate` (must read ok), then bare:
   `tools/gpu-run e9-v30-confirm uv run python eval/jobs/aa_runs.py runs/referee/pcb-w7nj/confirm.json` (~2 x 80 min).
4. Later step: e9_tables.py for v30 r1-r3 + v25 r1-r3 into scoreboard/reports/e9-dev-v30-confirm-table, then
   `uv run python scoreboard/tools/e9_dev_gain.py runs/referee/pcb-w7nj/gain_cfg.json`.

## Open
- Hidden test: October's 4 runs are used; a v30 yes cannot be promoted before November.
