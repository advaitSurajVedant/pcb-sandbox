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
- [run-suite-baseline-2] (+0/-0) Commit eval/ first: the run records `eval_commit`, and "+dirty" makes the
  result informational. Do not edit eval/ while a run is going (adapters are re-imported per board).
- [run-suite-baseline-3] (+0/-0) Run in the background, one suite run at a time (runs share runs/canaries/):
  `tools/q uv run python -m eval.run_suite eval/baselines/null.json smoke` (about 75 s incl. the gate), then
  `tools/q uv run python -m eval.run_suite eval/baselines/freerouting.json smoke` (up to 300 s per board).
- [run-suite-baseline-4] (+0/-0) Publish: `uv run python -m eval.baselines.publish runs/eval/<id>/smoke/summary.json`
  -> scoreboard/baselines/<id>-<suite_version>.json with a status ("e1" or "informational (<why>)").
- [run-suite-baseline-5] (+0/-0) Compare A against B: `python3 -m eval.compare runs/eval/<A>/smoke/summary.json
  runs/eval/<B>/smoke/summary.json` (decision JSON; smoke never promotes).

## Verify
- [run-suite-baseline-6] (+0/-0) summary.json meta: canary_gate {total 17, flagged 17, false_positives []},
  eval_commit without "+dirty", suite_sha256 equal to `sha256sum eval/suites/smoke.json`, no `subset`.
  null-router on smoke-v1: n 14, T0_failures 0, total_T1 0, mean_T2 0.0, mean_T3 0.0.

## Pitfalls
- [run-suite-baseline-7] (+0/-0) `--boards` / `--skip-gate` runs are never countable; publish labels them.
- [run-suite-baseline-8] (+0/-0) Freerouting: a hard kill loses the whole session; its job_timeout needs a
  grace period before the kill (eval/baselines/freerouting.py plan()). Its own "violations" count is not T3.
- [run-suite-baseline-9] (+0/-0) Routed files differ in bytes between identical runs (KiCad SES import uuids);
  compare copper, not sha256.
- [run-suite-baseline-10] (+0/-0) pkill/ps cannot reach a background run (each Bash command has its own PID
  namespace). To abandon a run, stop the task via the harness, or `mv runs/eval/<id>/<suite>` aside before
  rerunning, then check summary.json meta.started/eval_commit before publishing.
