# Referee handoff — pcb-981x step A + Step C pre-check (cycle 20261015-110817-c1)

## Done
- Step A: plan runs/referee/pcb-981x/confirm.json (runs/referee/pcb-981x/make_confirm.py plan|gate): specs r2/r3 =
  the r1 spec with only the id changed; release_commit 147094a (same as r1), router 61c105b, dev-v2-rs, cpus
  8-15,24-31, worktree runs/wt/e9-v25-confirm, record runs/referee/pcb-981x/confirm-record.json. Gate ok, dry run
  0 problems.
- LAUNCHED job e9-v25-confirm-20261015-112605 (11:26), job commit 2d0751d1, e9_tree_rule ok at it (1001 files).
- Step C pre-check (code only; no tools/holdout call): the lead's read is confirmed — hidden boards are scored on
  e8 terms (no rule set, designer errors counted, no refill). width_form() would also stop a fixed run (exit 6), and
  tools/holdout answers on mean T2 +-0.005 and T0/T1, not on clean counts. Dev-pool check (informational):
  runs/referee/pcb-981x/stepc_devpool.json. Request comms/rfc/2026-10-15-holdout-clean-rule.md, bead pcb-4x89
  (A fix first = my pick; B as is; A2 with the human's designer routed boards).

## Next
1. `tools/gpu-run --status e9-v25-confirm-20261015-112605`. No exit_code -> short handoff, stop.
2. After exit 0: check runs/eval/fr-keepout@v25-e9-r2/dev-v2-rs and -r3 have 56 rows each; Step B:
   `uv run python scoreboard/tools/e9_tables.py` on v25 r1, r2, r3 and v21 r1 (see the tool's docstring for the spec
   form RUN_DIR[::TREE_REV]); verdict by program.md lines 100-102 (v21's single run: a board clean there counts as
   clean in every v21 run); publish scoreboard/reports/e9-dev-v25-confirm.md/.json with line_gain.
3. Then launch place run 2 (placement-v4) per comms/handoffs/referee/2026-10-15-pcb-mrxc-step4a-dev-table.md "Next" 2.
4. Step C (hidden test) waits on the human's answer to pcb-4x89; edit nothing under eval/ until then.
