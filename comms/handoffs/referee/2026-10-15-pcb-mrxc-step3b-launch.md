# pcb-mrxc step 3b: dev-v2 e9 runs launched (cycle 20261015-054856-c1)

In short: the three router versions (the champion v21, v23, v25) are now being scored under the new clean rule on the
routing suite, one background job, about 4 to 5 hours. No numbers yet. No answer needed.

## Done
- Builder job fpxu-fast-20261015-052728: finished exit=0 (checked 05:58).
- `python3 runs/referee/pcb-mrxc/s3/make_plan.py dev HEAD` -> runs/referee/pcb-mrxc/s3/dev.json, release_commit
  147094a (HEAD, holds the e9 RELEASES line). `make_plan.py gate HEAD`: ok true, problems [].
- `aa_runs.py ... --dry-run`: problems []; runs fr-keepout@v21-e9-r1 (f5d8428), @v23-e9-r1 (4e90a05),
  @v25-e9-r1 (61c105b) on dev-v2-rs; worktree runs/wt/e9-dev-r1; CPUs 8-15,24-31.
- JOB **e9-dev-20261015-055912** started 05:59 (pid 163357, heartbeat seen). Nothing under eval/ edited.

## Next
1. `tools/gpu-run --status e9-dev-20261015-055912`. No exit_code -> short handoff, stop. Edit nothing under eval/.
2. After exit 0: the place runs, one job each, in runs/referee/pcb-mrxc/s3/place.json order:
   `tools/gpu-run e9-place-<k> <argv>` (argv from place.json; quote the --cmd value); check runs/eval/<run_id> is
   absent first. One Referee job at a time.
3. Step 4: tables per suite (clean per size band, mean T2, counted errors); read rows only after
   scoreboard/tools/e9_tree_rule.py reads ok on each run's tree.
