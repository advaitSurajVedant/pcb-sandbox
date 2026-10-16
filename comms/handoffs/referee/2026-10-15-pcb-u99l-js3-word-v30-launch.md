# Referee handoff 2026-10-15 22:10 (cycle 20261015-214944-c1)

## Done
- pcb-u99l CLOSED: joint-search-v3 SCREEN FAIL vs placement-v4-place-v2-rs-e9-r1 (scoreboard/reports/e9-screen-joint-search-v3.md/.json,
  table e9-screen-joint-search-v3-table.md/.json). Clean 13 vs 13 (same boards, 9/3/1), no T0/T1 added (1 -> 0),
  mean T2 +.003376; layout better on wasted gaps and area per connection, worse on via spots (6.4615 -> 6.6154) -> fail.
  Both pcb-u99l versions (placement-v6, joint-search-v3) failed the screen the same way; no more runs of either.
- pcb-3pzo (fr-keepout@v30 screen) IN PROGRESS: job e9-v30-screen-20261015-220856 launched 22:08 from HEAD 47479b6e
  (e9_tree_rule ok, e9+h3), plan runs/referee/pcb-3pzo/screen.json, dry run problems [].

## Next
1. `tools/gpu-run --status e9-v30-screen-20261015-220856`. Running: poll once, end the step.
2. Exit 0: `uv run python scoreboard/tools/e9_tables.py dev-v2-rs scoreboard/reports/e9-dev-v30-screen-table <v30 r1 dir> <v25 r1..r3 dirs>`
   (dirs runs/eval/<run id>/dev-v2-rs; add ::<tree rev> as in the published dev table), then the word by the bead's bar
   (vs v25's clean-in-every-run 35 = 21/8/6: +2 clean or +1 large, none lost, no T0/T1 added, mean T2 >= .951646;
   or equal clean and better on 2 of 4 layout numbers, worse on none). e9_screen.py is place-only (kind place, BEST
   one run): a dev screen against v25's 3 runs needs its own tool with rules in the docstring BEFORE any v30 row is read.
   Write scoreboard/reports/e9-dev-v30-screen.md/.json; append fr-keepout@v30 to scoreboard/evaluated.txt ("<id> <sha>").
3. Then pcb-gfqc (fr-keepout@v31 screen) launch: plan like pcb-3pzo's make_plan.py, v31's own commit; only when v30's job has ended.
