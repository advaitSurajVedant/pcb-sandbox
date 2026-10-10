task: pcb-t4e (hidden test for the promote decision on fr-keepout@v21)   status: CLOSED
task: pcb-npg (e6 noise floor and bar of fr-keepout@v21), STEP 1 = launch   status: launched, bead DEFERRED +5h
cycle: 20261010-092044-c1 (pcb-t4e steps 0 and a to e: 17 tool calls, budget 15; pcb-npg step 1: 21, budget 20)

RESULT pcb-t4e
- Step 0, bare, by id: [holdout] promote-fr-keepout-v21-20261010-064018 (promote-fr-keepout-v21, need not-worse):
  yes (209 boards). The same line as at 09:03:36.
- scoreboard/reports/2026-10-10-fr-keepout-v21-e5.json: "hidden_test" = {"decision": "promote-fr-keepout-v21",
  "need": "not-worse", "answer": "yes"} (three keys, eval/PROTOCOL.md section 10, line 215); hidden_test_note is one
  sentence (answer, read time, run id, 209 boards, v21 f5d8428 against v16 20c48ec, an e5 run launched 43 min before
  e6 was accepted).
- scoreboard/reports/2026-10-10-fr-keepout-v21-e5.md line 7: the sentence now reads "Hidden test
  (promote-fr-keepout-v21, candidate fr-keepout@v21, need not-worse): yes, 2026-10-10, 209 boards." The rest of the
  line is as it was, including "promote, pending hidden test" and "scoreboard/champions.json is unchanged".
- Checks: jq '.hidden_test' shows the three keys; scoreboard tests exit 0 (runs/logs/20261010-093931-uv-4.log); no
  code under scoreboard/tools or eval reads hidden_test (rg: verdict_rerun.py 725-726 only writes it).
- Note on the bead: "HIDDEN TEST ANSWERED yes 09:39:49, 209 boards, ...". Month: 1 of 4 runs (one bare
  tools/holdout --status; the two plumbing runs are listed and not counted). The finished status line prints no
  start, end or duration; the start 06:40:18 is from the earlier "running since" lines.
- Not done, by the bead: champions.json (still names v16), any freeze, any second hidden test. No per-board result
  of the hidden test was read or written.

RESULT pcb-npg step 1
- AA JOB LAUNCHED e6-aa-j1-20261010-094152 at 09:41:52 (host pid 2216538), bare:
  tools/gpu-run e6-aa-j1 uv run python eval/jobs/aa_runs.py runs/referee/e6-aa/job1.json
- Plan runs/referee/e6-aa/job1.json (made by runs/referee/e6-aa/make_plan.py): 6 full-suite runs in this order:
  fr-keepout@v21-e6-aa1 dev-v2, aa1 dev (dev-v1), aa2 dev-v2, aa2 dev, aa3 dev-v2, aa3 dev; router f5d8428;
  CPUs 0-7,16-23; record runs/referee/e6-aa/job1-record.json (rewritten after each run).
- Eval tree: a detached worktree runs/wt/e6-aa-job1 at the e6 release commit
  cce1b7cd7646cd12916b5f73ea33da4d79d507c1 (git rev-parse in it at 09:42:02), not the main tree. Each summary.json
  must carry evaluator e6 and that eval_commit; aa_runs.py fails a run that does not.
- Before the launch: git status --short -- router eval empty at HEAD 7f20248; eval/RELEASES ends with the e6 line;
  cce1b7c:eval/VERSION = e6; eval at HEAD against cce1b7c = RELEASES plus 1 line. Spec = fr-keepout.json at f5d8428
  (version 21) plus run id, cpu_wrap prefix and run block; it differs from v21's e5 run spec in id and run block
  only (asserted in make_plan.py). Dry run: problems none. Load 09:41:34: 1.00, 1.12, 1.21 (32 CPUs); pressure
  some avg10 0.00. Newest earlier job e5-v21-rr-20261010-044913: finished exit=0.
- One status call after the launch: running, out.log empty (it prints one JSON line at the end).
- Estimate, not measured: ends about 14:40 (3 x (4990 s + about 1000 s)).

WHILE THE JOB RUNS
- Foreground work on CPUs 8-15,24-31 only.
- .py edits under eval/ in the main tree do not reach the runs, with two exceptions the job reads from the main
  tree before each run: eval/jobs/cpu_wrap.py and scoreboard/tools/check_router_pin.py. Leave both alone. A tracked
  edit under eval/ is a release matter anyway.
- One bare tools/gpu-run --status e6-aa-j1-20261010-094152 per step at most. A failed run keeps the worktree and
  the job exits 1; the other runs may still count (see the record file).

Not checked: any row of the new runs (none exists yet); that dev-v2's git-ignored sources resolve from the worktree
under e6 (they did for the e5 jobs with the same code path; the first run's log will show it).

next
- pcb-npg step 2 (noise floors) when the lead's PLAN names it after exit code 0: scoreboard/noise/e6-dev-v2.json,
  e6-dev-v1.json and the report (generator scoreboard/tools/noise_e5.py, then rows_e5.py; playbook draft
  publish-noise-floor-and-bar). An error row or a T0 failure in any run: list it and stop before step 3.
- Until then: the beads STATUS.md Next names (placement Referee numbers pcb-k9f, pcb-n03), on CPUs 8-15,24-31.
