---
name: run-suite-baseline
description: Run a candidate or baseline spec on a suite manifest with the canary gate, publish baseline numbers and compare two runs (eval/run_suite.py, eval/compare.py).
roles: [referee]
created: 2026-10-07
verified_by: [pcb-hju]
---
## When to use
- [run-suite-baseline-1] (+0/-0) Producing suite-level numbers for a spec (eval/baselines/*.json or a candidate
  spec {id, command with {input} {output} {budget_s} {seed}, seeds}). Not for scoring one routed board by hand:
  that is playbook score-board-pair.

## Steps
- [run-suite-baseline-2] (+1/-0) Commit eval/ first: the run records `eval_commit`, and "+dirty" makes the
  result informational. Do not edit eval/ while a run is going (adapters are re-imported per board).
- [run-suite-baseline-3] (+0/-0) Run in the background, one suite run at a time (runs share runs/canaries/):
  `tools/q uv run python -m eval.run_suite eval/baselines/null.json smoke` (about 75 s incl. the gate), then
  `tools/q uv run python -m eval.run_suite eval/baselines/freerouting.json smoke` (up to 300 s per board).
- [run-suite-baseline-4] (+2/-0) Publish: `uv run python -m eval.baselines.publish runs/eval/<id>/smoke/summary.json`
  -> scoreboard/baselines/<id>-<suite_version>.json with a status ("e1" or "informational (<why>)").
- [run-suite-baseline-5] (+1/-0) Compare A against B: `python3 -m eval.compare runs/eval/<A>/smoke/summary.json
  runs/eval/<B>/smoke/summary.json` (decision JSON; smoke never promotes).
- [run-suite-baseline-14] (+0/-0) Candidate while HEAD eval/ differs from the release (pcb-yr5): `git worktree add
  --detach runs/wt/e1 1e396ba`, `git -C runs/wt/e1 restore --source=master --worktree -- router`, check
  `git -C runs/wt/e1 status --porcelain -- eval` is empty, then run_suite + publish inside the worktree (uv builds
  its env there; eval.__file__ must resolve in it). Copy runs/eval/<id> and the baseline file to the main tree
  with absolute paths, then `git worktree remove --force runs/wt/e1`.

## Verify
- [run-suite-baseline-6] (+2/-0) summary.json meta: canary_gate {total 17, flagged 17, false_positives []},
  eval_commit without "+dirty", suite_sha256 equal to `sha256sum eval/suites/smoke.json`, no `subset`.
  null-router on smoke-v1: n 14, T0_failures 0, total_T1 0, mean_T2 0.0, mean_T3 0.0.

## Pitfalls
- [run-suite-baseline-7] (+0/-0) `--boards` / `--skip-gate` runs are never countable; publish labels them.
- [run-suite-baseline-8] (+0/-0) Freerouting: a hard kill loses the whole session; its job_timeout needs a
  grace period before the kill (eval/baselines/freerouting.py plan()). Its own "violations" count is not T3.
- [run-suite-baseline-9] (+0/-0) Routed files differ in bytes between identical runs (KiCad SES import uuids);
  compare copper, not sha256.
- [run-suite-baseline-10] (+1/-0) pkill/ps cannot reach a background run (each Bash command has its own PID
  namespace). To abandon a run, stop the task via the harness, or `mv runs/eval/<id>/<suite>` aside before
  rerunning, then check summary.json meta.started/eval_commit before publishing.
- [run-suite-baseline-11] (+1/-0) A Freerouting smoke run (about 17 min) exceeds one foreground Bash call
  (max 10 min). Start it with run_in_background, then keep the session busy with foreground waits:
  `timeout 570 bash -c 'until [ -f runs/eval/<id>/smoke/summary.json ]; do sleep 15; done'` (twice).
  Do not end the session while it runs. Null (75 s) fits in the foreground.
- [run-suite-baseline-12] (+1/-0) Since e1 (release commit in eval/RELEASES) any change to a tracked file
  under eval/ except VERSION/RELEASES, even a test or README line, makes publish label runs "informational
  (eval/ ... differs from release ...)". Scratch scripts go to runs/referee/, not eval/.
- [run-suite-baseline-13] (+0/-0) Reproducibility check against an earlier published run: per-board tiers and
  flags (skip runtime/paths), clean-pass set, input sha256. Freerouting differs run to run on stickhub T3
  and time-limited kit-dev-coldfire only (pcb-m9f); anything else is a finding.
