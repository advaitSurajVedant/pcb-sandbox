# pcb-mrxc step 4 prep: table tool ready, dev job still running (cycle 20261015-082506-c1)

In short: the routing-suite scoring job has finished two of its three versions (v21 at 07:19, v23 at 08:30); the
third (v25) runs until about 09:50. The tool that writes the clean-boards-per-size-band tables is written, tested on
made-up rows, and checked on the two finished runs (its v21 count, 20/6/6 = 32 of 56, equals the lead's own read).
No table is published yet. No answer needed.

## Done
- `tools/gpu-run --status e9-dev-20261015-055912`: running (heartbeat fresh at 08:42). runs/eval/fr-keepout@v23-e9-r1
  has 56 rows + summary.json (08:30); v25 folder not there yet.
- e9 guard: `e9_tree_rule.py 147094a` ok; the job worktree runs/wt/e9-dev-r1 (HEAD 147094a, eval/ clean) ok on its
  working files (run the worktree's own copy of the guard).
- NEW scoreboard/tools/e9_tables.py (rules in its docstring, fixed before any real row: board set from the rs suite
  file, e9 guard per run tree, clean = clean_pass (+ P0_ok on place), mean T2 the evaluator's rule (None = 0) with an
  uncensored mean beside it, counted errors = sum T3_drc_errors, T3_all beside, cap flags, layout means over clean
  boards). Run spec `RUN_DIR[::TREE_REV]` ("::" because run ids hold "@"); place runs NEED ::<job commit>.
  scoreboard/tests/test_e9_tables.py: 4 pass (made-up rows).
- Partial, informational: runs/referee/pcb-mrxc/s4/dev-partial-v21-v23.{md,json}: v21 32 of 56 (20/6/6), v23 35 of 56
  (21/8/6); no censored row, no T2-None row, no cap flag. Not a published table.

## Next
1. `tools/gpu-run --status e9-dev-20261015-055912`. No exit_code -> short handoff, stop. Edit nothing under eval/.
2. After exit 0: dev table `uv run python scoreboard/tools/e9_tables.py dev-v2-rs scoreboard/reports/e9-table-dev-v2
   runs/eval/fr-keepout@v21-e9-r1/dev-v2-rs runs/eval/fr-keepout@v23-e9-r1/dev-v2-rs
   runs/eval/fr-keepout@v25-e9-r1/dev-v2-rs` (must print ok true).
3. Then the place runs, one job each, in runs/referee/pcb-mrxc/s3/place.json order (`tools/gpu-run e9-place-<k>
   <argv>`, quote the --cmd value; runs/eval/<run_id> absent first). Note each job's commit (runs/jobs/<id>/commit)
   for the place table's `::TREE_REV`.
4. After the three place runs: `e9_tables.py place-v2-rs scoreboard/reports/e9-table-place-v2
   runs/eval/<run_id>/place-v2-rs::<commit> ...`; then close pcb-mrxc with both tables.
