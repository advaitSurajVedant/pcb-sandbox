# Referee handoff 2026-10-21 (cycle 20261021-170359-c1): pcb-u6kj, e10 v34 bar published, js-v5 launched

Task: pcb-u6kj (e10 release: owner-set 600 s on dev-v2 + designers' wide widths). Stays in_progress, deferred while
the place job runs.

Done this step
- v34's e10 dev-v2-rs2 run 1 (job e10-v34-r1-20261021-151059, exit 0, 56 rows, 0 censored) tallied and published:
  scoreboard/reports/e10-table-dev-v2-v34-r1.{md,json} (new tool scoreboard/tools/e10_tables.py + tests
  scoreboard/tests/test_e10_tables.py, rules written before the tally) and the bar
  scoreboard/reports/e10-bar-dev-v2-v34.{md,json}.
  Clean 42 of 56 (25/10/7), T0 fails 0, T1 boards 0, mean T2 .983057 (small .999182, medium .996670, large .947986).
  Clean in all 3 e9 runs (43) but not here: NunchukRF_V3 (2 opens, not on its wide nets), ponchoeduciaaiot (2 opens,
  one on its wide net R14-Pad2), wavegen (1 open, NO wide net: budget or spread). Gained: dropbot-front-panel,
  mearm ServoPCB. Open nets: runs/referee/pcb-u6kj/e10_v34/open_nets.py (first DRC after refill; JSON in lost/).
- Identity rule for e10 runs (in the tool docstring): the run tree holds e10's content under the e10 guard AND the main
  tree's working files pass the guard. Needed because the v34 job ran at 6be720d5, whose RELEASES predates the line.
- champions.json unchanged (no promote decision).
- Job e10-js5-r1-20261021-171303 LAUNCHED 17:13: joint-search-v5 on place-v2-rs2, pin34 (pin_v34.json unchanged),
  run id joint-search-v5-place-v2-rs2-e10-pin34-r1, job commit 908d491e (e10 guard ok), CPUs 8-15,24-31.
  Record: runs/referee/pcb-u6kj/e10_js5/launch.json (holds the exact table command to read it).

Next
1. `tools/gpu-run --status e10-js5-r1-20261021-171303` (e9 js-v5 took ~50 min for 35 boards). Count rows only with
   wc -l on runs/eval/joint-search-v5-place-v2-rs2-e10-pin34-r1/place-v2-rs2/rows.jsonl while it runs.
2. On exit 0: run the "read_with" command from launch.json; publish the place table + a bar md (clean per band,
   P0 fails, T0/T1, mean T2; compare with js-v5's 3 e9 runs: add --e9 with the three e9 js-v5 run dirs
   runs/eval/joint-search-v5-place-v2-rs-e9-pin34-r{1..3}/place-v2-rs, check the names first).
3. Then pcb-u6kj can close (outcome + links); pcb-nc4l (structure score check on v34's fresh e10 run) is the lead's
   call (share cap).
Tests: eval all passed (runs/logs/20261021-170828-uv-4.log); scoreboard 653 passed, 3 skipped after updating
test_structure_score's block test to the owner-accepted VERSION 3 rule (stale since 958e275a; scoring code untouched).
Open: E0 DRC JSON is not kept by the dev runner (same as every e9 run); stated in the bar report.
