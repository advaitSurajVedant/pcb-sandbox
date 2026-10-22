---
name: v37-screen
description: pcb-9f4t 10-21: fr-keepout@v37 one-run e10 dev-v2 screen vs v34 e10 r1; screen tool screen_e10.py + cfg ready; launch recipe for a screen = copy the bar's make_plan
metadata:
  type: project
---
10-22 c001105: r3 at 46/56 at 00:21, not waited. e10_tables.check_identity refused ALL e10 runs once e11 went live
(main tree not e10's content); amended with _e11_live() before any r3 row (identity_check.py ok). NEXT unchanged.
Lesson: an owner's VERSION bump turns every "main tree = old release" clause red; check the old tally tools right away.
10-21 c223957: r3 LAUNCHED 22:48, job e10-v37-r3-20261021-224846 (end near 00:40). r2 = r1 exactly: 44 clean, same set (peek_r2.py).
Gate r3 first refused on v38 in the candidate file; cand_problem() now passes a later version extending v37 (selftest 6/6).
NEXT when r3 ends: line_gain r1-r3 vs bar v34-e10-r1 by the Gain rules (lead's Gain rules in program.md), report + json.
Lesson: a whole-file equality check on a one-version-at-a-time file fires on every new registration; check the pinned entry.
10-21 c204058: r2 LAUNCHED 20:52 PDT, job e10-v37-r2-20261021-205251 (gate r2 ok after the driver's commit); task deferred.
NEXT when r2 ends: `make_plan_rep.py gate r3`, bare gpu-run e10-v37-r3 ... plan_r3.json; line_gain r1-r3 after r3.
10-21 c195641: r1 ENDED exit 0; screen word GAIN, clean 44 vs bar 42 (gained Horticulture_Light_EQ, wavegen; lost 0).
r2 NOT launched: its gate refuses while eval/ is uncommitted (e11 staged; the driver commits at step end). NEXT step:
`uv run python runs/referee/pcb-9f4t/make_plan_rep.py gate r2`, then the bare gpu-run line below; r3 after r2 ends.
pcb-9f4t (lead's P0). LAUNCHED 10-21 18:31 PDT: job e10-v37-r1-20261021-183151; expect the end near 20:25 (v34 took 6721 s).
19:52: 33 of 56. CONFIRM PLANS READY (not launched): make_plan_rep.py -> plan_r2.json, plan_r3.json (dry-run clean). On GAIN:
`make_plan_rep.py gate r2` then bare `tools/gpu-run e10-v37-r2 uv run python eval/jobs/aa_runs.py runs/referee/pcb-9f4t/plan_r2.json`.
Lesson: r1's make_plan.py gate fails now (builder edited router/ after cf3c429b), but aa_runs pins router/ to the plan's
commit byte for byte, so a repeat run's gate checks "same router commit as r1", and lists later edits as info only.
19:42: 30 of 56; builder ldt0-step8 (19:41) on CPUs 0-7,16-23, disjoint, load 8.6. 19:35: 29 of 56 rows (large boards left; lead now says end near 20:40). 19:23: 28 of 56 rows. 19:02: 11 of 56 rows (end still near 20:25). 18:52: 3 of 56 rows; builder's ldt0-step6 job (18:51) pins CPUs 0-7,16-23, ours 8-15,24-31 (disjoint). Check a builder
job's pinning whenever load rises during a scored run; name it beside the table if a board hits the cap.
Files: runs/referee/pcb-9f4t/{make_plan.py, plan.json, specs/, screen_v37.json, test_screen.py, selftest/}.
Rows land LIVE in runs/wt/e10-v37-r1/runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2/ (worktree); aa_runs.py copies them to
runs/eval/<id>/<suite>/ only at the end. Progress = wc -l of the worktree's results.jsonl.
NEXT when the job ends: `uv run python scoreboard/tools/screen_e10.py runs/referee/pcb-9f4t/screen_v37.json` (writes
scoreboard/reports/e10-screen-dev-v2-v37-r1.{md,json} with line_gain_screen); on GAIN launch r2 in the same step.
Tool checked 10-21: made-up rows 9/9; v34 vs itself = NO GAIN 42/42 (matches the bar); wrong switch list refused.
A next screen = a new cfg for screen_e10.py (fields: suite, bar, bar_rows_sha256, cand, new_switches, e9, key_boards,
need_more, max_t2_drop, out), never a copy of the tool.

SCREEN LAUNCH RECIPE (worked first try): copy the bar run's make_plan (runs/referee/pcb-u6kj/e10_v34/make_plan.py) and keep
its release commit, CPUs, suite and cpu_wrap prefix. Set router_commit = the builder's commit that REGISTERED the version.
Assert that the new command = the bar's command + only the new switch. Gate: check that later router/ edits stay off the path.
Then `aa_runs.py --dry-run` and a bare tools/gpu-run. jq works for reading JSON fields (python -c is refused).
Bash: `jq ... > file && uv run ...` in one call is refused; split into two calls.
