# pcb-mrxc step 4a: routing table published, first placement run started (cycle 20261015-095502-c1)

In short: the routing-suite scoring job under the new clean rule finished without a failure, and its table is
published: of 56 routing boards, Router v21 (the champion) leaves 32 clean, v23 35 and v25 37. By size band
(small/medium/large): v21 20/6/6, v23 21/8/6, v25 23/8/6. v25 has the most clean boards, which picks the version
the router's last planned step builds on. The first of the three placement-suite runs (grid packing) started at
10:04 and should take a few hours; the other two follow one at a time. No answer needed.

## Done
- `tools/gpu-run --status e9-dev-20261015-055912`: finished exit 0; record runs/referee/pcb-mrxc/s3/dev-record.json
  (3 runs done, 56 rows each, none censored, worktree removed).
- `uv run python scoreboard/tools/e9_tables.py dev-v2-rs scoreboard/reports/e9-table-dev-v2 <3 run dirs>` ->
  ok true, problems []. Published scoreboard/reports/e9-table-dev-v2.md + .json (rows sha256 and trees in the .json).
  | run | clean (s/m/l) | mean T2 | counted errors | T3_all |
  | v21 | 32 (20/6/6) | .9508 | 106 | 3567 |
  | v23 | 35 (21/8/6) | .9698 | 63 | 3524 |
  | v25 | 37 (23/8/6) | .9577 | 65 | 3526 |
  No cap flag, no T2-None row. Layout means over clean boards in the .md.
- Place run 1 launched: `tools/gpu-run e9-place-1 uv run python eval/jobs/place_release.py grid-place-v2-rs-e9-r1
  --source grid --manifest eval/suites/rs/place-v2-rs/place-v2-rs.json --jobs 4 --cpus 8-15,24-31` ->
  job e9-place-1-20261015-100449, commit 56de720 (`e9_tree_rule.py 56de720` ok, 1001 files).

## Next
1. `tools/gpu-run --status e9-place-1-20261015-100449`. No exit_code -> short handoff, stop. Edit nothing under eval/.
2. After exit 0: check runs/eval/grid-place-v2-rs-e9-r1 has rows; launch run 2 (placement-v4) with the argv in
   runs/referee/pcb-mrxc/s3/place.json (quote the --cmd value; job name e9-place-2); note its commit; guard it.
3. Then run 3 (joint-search-v2, e9-place-3), same way.
4. Place table: `e9_tables.py place-v2-rs scoreboard/reports/e9-table-place-v2
   runs/eval/grid-place-v2-rs-e9-r1/place-v2-rs::56de720 <run2>::<commit2> <run3>::<commit3>` (check the run folder
   layout first: the suite subfolder name), must print ok true; then close pcb-mrxc with both tables.
