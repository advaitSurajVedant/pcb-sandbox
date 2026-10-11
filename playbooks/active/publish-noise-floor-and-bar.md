---
name: publish-noise-floor-and-bar
description: After an evaluator, suite or champion change: from 3 A/A runs of the champion, publish the noise floor, the champion bar rows, the reference rows and the champions.json block.
roles: [referee]
created: 2026-10-10
verified_by: [pcb-2mc]
---
## When to use
- [publish-noise-floor-and-bar-1] (+0/-0) A new evaluator release, suite or champion (program.md, Plateau and pivot rules: Noise floor, New champion). Not for scoring a candidate (score-candidate-release) and not for a promote decision: the champion does not change here.
- [publish-noise-floor-and-bar-2] (+0/-0) Takes 3 or 4 referee steps: one detached job per step, never wait on a job inside a step. Verified for e5 on dev-v2 and dev-v1 (pcb-2mc, 2026-10-09 and 2026-10-10).

## Steps
- [publish-noise-floor-and-bar-3] (+0/-0) Spec copies, one id per run (two runs of one id overwrite runs/eval/<id>/<suite>): `python3 runs/referee/e5-aa/make_specs.py` is the pattern (ids <champion>-<release>-aa1..3; the reference spec from `git show <release commit>:eval/baselines/freerouting.json`). Job plans job<N>.json: release commit, worktree runs/wt/<name>, CPUs 0-7,16-23, champion and reference runs interleaved.
- [publish-noise-floor-and-bar-4] (+0/-0) Dry run, then launch bare (no cd, pipe or redirect): `uv run python eval/jobs/aa_runs.py runs/referee/e5-aa/job1.json --dry-run` must print "problems": []; then `tools/gpu-run e5-aa-j1 uv run python eval/jobs/aa_runs.py runs/referee/e5-aa/job1.json`. bd note the job id, handoff, end the step. No edits in eval/jobs/ or router/ while it runs.
- [publish-noise-floor-and-bar-5] (+0/-0) Next step: bare `tools/gpu-run --status <job id>`; with exit code 0 and all records "done", copy scoreboard/tools/noise_e5.py and rows_e5.py for the new release (RELEASE, RELEASE_COMMIT, EVAL_TREE, CHAMPION, ROUTER_COMMIT, RUN_IDS or CH_RUNS, SUITES, RECORDS, REPORT, EXPECTED at the top of each).
- [publish-noise-floor-and-bar-6] (+0/-0) Floors first: `uv run python scoreboard/tools/noise_e5.py --check` (writes nothing), then without --check. Writes scoreboard/noise/<release>-<suite>.json and the noise report. Floor = max(2.5 x SE, 0.005) per group; SE = sqrt(2 x sum of board variances) / n.
- [publish-noise-floor-and-bar-7] (+0/-0) Put the mean of the noise file's run means per group (5 decimals) into EXPECTED of rows_e5.py, then `uv run python scoreboard/tools/rows_e5.py --check`, then without --check. Writes scoreboard/baselines/<champion>-<release>-<suite>.json (bar = per-board mean T2 of the 3 runs), the reference rows (one run: the file says so), the champions.json block (old block moves under "previous") and the report.

## Verify
- [publish-noise-floor-and-bar-8] (+0/-0) Both scripts print "problems": [] and the list of written files; a second run of rows_e5.py rewrites the same bytes.
- [publish-noise-floor-and-bar-9] (+0/-0) `tools/q uv run pytest -q scoreboard/tests` exits 0 (e5: 41 pass, 1 skip). test_rows_e5.py recomputes the group means from the committed rows and compares them with the noise file to 5 decimals.
- [publish-noise-floor-and-bar-10] (+1/-0) Read the report before closing: censored rows, boards at or over 300 s, error rows, T0 failures, capped DRC types (is unconnected, short or clearance among them?), each run's load (per board, not only at the run's start and end: sort the noise file's `.boards[].load1_start_by_run` by `started_by_run`; on 2026-10-10 e6's aa2 had 20 boards started at a 1-minute load above 6, up to 62, with 5-minute values of 1.43 and 1.54 at the run's ends, and the report did not name it), and the board with most of the variance.

## Pitfalls
- [publish-noise-floor-and-bar-11] (+0/-0) Do not count T0 failures, clean boards or error rows from raw fields. An evaluator error row has row status "ok" and T0_integrity_ok true, but flags ["error"] and null T1, T2, T3; the evaluator counts it as a T0 failure with T2 = 0. Use eval/compare.board_value and aggregate and check each run against its stored summary aggregate (rows_e5.py does both).
- [publish-noise-floor-and-bar-12] (+1/-0) Generators of published files belong in scoreboard/tools/, not runs/referee/ (git ignores runs/, so the file could not be rebuilt from the repository).
- [publish-noise-floor-and-bar-13] (+0/-0) A 3-run bar has no single champion_run, so scoreboard/tools/report_candidate.py cannot pair a candidate with it yet (open in pcb-wfb). Do not point champion_run at one of the three runs to make it work: that would change the bar.
- [publish-noise-floor-and-bar-14] (+0/-0) Rows of other versions that sit in the same job (for example a candidate appended to job 2) are not opened here; the scripts read only the ids listed at their top.
