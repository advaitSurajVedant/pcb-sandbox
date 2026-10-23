---
name: screen-router-version-stop-after-run1
description: Screen a new router version against the champion's 3-run bar as one 3-run job with a written stop after run 1: copy, freeze, launch, stop check, stop, read.
roles: [referee]
created: 2026-10-22
verified_by: [pcb-gw0s, pcb-olus]
---
## When to use
- [screen-router-version-stop-after-run1-1] (+0/-0) A lead task screens fr-keepout@vN (champion's command + switches) on dev-v2-rs2 under the live release, as one 3-run job, with the lead's written stop rule after run 1: (a) a bar board unclean in run 1, or (b) no board outside the bar's clean set clean in run 1. Not for placement suites (place_release.py has no release worktree).
- [screen-router-version-stop-after-run1-2] (+0/-0) STEP 0 first: `rg -n "vN" registry/ router/candidates/`; nothing registered -> close the task "nothing registered" and stop (pcb-71nw).

## Steps
- [screen-router-version-stop-after-run1-3] (+0/-0) Launch step: copy runs/referee/pcb-gw0s/{make_plan.py, stop_check.py, read_v44.py, selftest_stop.py, selftest_read.py} to runs/referee/<id>/; change only constants (candidate id, registration commit, EXTRA switches, output names, JOB). Bar identity = the champion's stored runs with rows sha from its confirm report.
- [screen-router-version-stop-after-run1-4] (+0/-0) `uv run python runs/referee/<id>/make_plan.py plan`, then `... make_plan.py gate` (must read ok), then both self-tests, then write frozen.sha256 (root-relative paths) BEFORE any candidate row exists.
- [screen-router-version-stop-after-run1-5] (+0/-0) Launch bare, alone: `tools/gpu-run <job> uv run python eval/jobs/aa_runs.py runs/referee/<id>/plan.json`. Note the job id in the bead (--append-notes). About 2.2-2.3 h a run.
- [screen-router-version-stop-after-run1-6] (+0/-0) Poll step (after runs/eval/<cand>-e11-r1/dev-v2-rs2 exists; aa_runs copies a run there only when it is done): `sha256sum -c runs/referee/<id>/frozen.sha256`, then `uv run python runs/referee/<id>/stop_check.py`.
- [screen-router-version-stop-after-run1-7] (+0/-0) action stop -> quote the rule, then bare `tools/gpu-run --stop <job>` (takes only the id). let_run -> wait for exit 0 and 3 runs.
- [screen-router-version-stop-after-run1-8] (+0/-0) Read: `uv run python runs/referee/<id>/read_vN.py` (stopped or full mode, writes scoreboard/reports/e11-screen-dev-v2-vN.{json,md} with line_gain). Append "fr-keepout@vN <sha7>" to scoreboard/evaluated.txt; champions.json only on YES, as a separate step.

## Verify
- [screen-router-version-stop-after-run1-9] (+0/-0) `tools/gpu-run --status <job>` reads "stopped (tools/gpu-run --stop)" after a stop; read_vN prints {"ok": true, "mode": ..., "line_gain": ...}; `tools/q uv run pytest -q scoreboard/tests` passes after the evaluated.txt line.

## Pitfalls
- [screen-router-version-stop-after-run1-10] (+0/-0) frozen.sha256 holds repo-root paths: run sha256sum -c from the root, not after cd into the folder.
- [screen-router-version-stop-after-run1-11] (+0/-0) gain_e11.py main() checks its bar as e10 rows: the reader calls the frozen decide() with a cfg bar instead of copying the tool.
- [screen-router-version-stop-after-run1-13] (+0/-0) The job id (name + launch time) exists only after the launch: freeze make_plan/plan/specs before it, set JOB in stop_check/read with a placeholder, fill it right after the launch, re-run both self-tests, then append their hashes (still before any row; pcb-olus). gpu-run needs only eval/jobs/aa_runs.py and router/ eval/ committed; the plan under runs/ may be new.
- [screen-router-version-stop-after-run1-12] (+0/-0) While e12 is only staged in the main tree, main-tree reads need the only_e12_stage acceptance (stop_check/read record it in "reader_used").
