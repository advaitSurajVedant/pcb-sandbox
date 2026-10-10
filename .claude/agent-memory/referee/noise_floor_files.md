---
name: noise-floor-files
description: How the e5 noise floors and the e5 champion bar/reference rows were built (A/A runs, SE formula, generators, evaluator-rule pitfalls) and what to check before publishing either
metadata:
  type: project
---

Generators of published scoreboard files live in scoreboard/tools/ with a test in scoreboard/tests/, never in
runs/referee/ (runs/ is git-ignored, so a `generated_by` path there cannot be reproduced from the repository).
Job plans, spec copies and job records may stay under runs/referee/<topic>/ (run artifacts).

**Why:** on 2026-10-09 (pcb-2mc step 3) the first draft of the noise script sat in runs/referee/e5-aa/ like the e3
prior art; `git ls-files runs/referee/e5-aa` was empty. Moved to scoreboard/tools/noise_e5.py before publishing.

**How to apply:** for the next noise floor and champion bar (any evaluator, suite or champion change):
- A/A runs through eval/jobs/aa_runs.py job plans (release worktree, CPUs 0-7,16-23, one spec copy and id per run,
  cpu_wrap prefix); a new reference spec comes from `git show <release commit>:eval/baselines/<spec>.json`
  (runs/referee/e5-aa/make_fr250.py is the pattern). Dry run must print "problems": [] before the bare launch.
  e6 launch (pcb-npg, 2026-10-10): runs/referee/e6-aa/make_plan.py writes the 3 spec copies from
  `git show <router commit>:router/candidates/<line>.json` and the plan in one call (copy it for the next
  release or champion; constants at the top). The plan's release_commit becomes each run's eval_commit (the
  worktree's HEAD), so name the RELEASES release commit itself (e6: cce1b7c; the e5 jobs used 55827e7, the commit
  of the RELEASES line, equal apart from bookkeeping). The runs import eval from the worktree; from the main tree
  the job reads only eval/jobs/cpu_wrap.py and scoreboard/tools/check_router_pin.py before each run. Launch took
  21 tool calls. Order used: aa1 dev-v2, aa1 dev, aa2 ..., so an early death still leaves whole runs.
- scoreboard/tools/noise_e5.py (floors) and rows_e5.py (champion bar = per-board mean T2 of the 3 runs, reference
  rows, champions.json block, report) are hard-wired to e5 (RUN_IDS/CH_RUNS, SUITES, RECORDS, EXPECTED at the top):
  copy or parametrise. Both write nothing when a check fails; `--check` is the dry run. Order: noise first, rows
  second (rows_e5 checks its rows against the noise file board by board).
- SE = sqrt(2 x sum of board variances) / n with the sample sd (ddof 1); cross-check sqrt(2) x sd of run means.
  Decide the primary formula before looking at the numbers.
- Before publishing, list: censored rows, boards at or over the budget, capped DRC types (which are error types,
  and whether unconnected/short/clearance is among them), each run's load from the job record, and the board that
  carries most of the variance (with the SE without it). See [[kicad-cli-drc-quirks]] and [[seed-spread-check]].
- Never re-derive T0, clean or group aggregates from raw tier fields. Use eval/compare.board_value and aggregate
  (check `git diff --quiet <release commit> -- eval/compare.py`) and assert that compare.aggregate of a run's rows
  equals its stored summary aggregate. **Why:** an evaluator error row has row status "ok" and T0_integrity_ok true,
  but flags ["error"], null T1/T2/T3, and the evaluator counts it as a T0 failure with T2 = 0. My first rows_e5 draft
  said 0 T0 failures where the stored aggregate said 1 (Freerouting 2.4.1, dev-v2, Horticulture board: "legal-completion
  pruning did not converge", pcb-bmg). Count error rows from the flag, not from row status.
- A 3-run bar has no single champion_run: champions.json e5 entries list champion_runs + sha256 instead, and
  report_candidate.py (pairs with one run) cannot use them until a pairing rule exists (open in pcb-wfb, 2026-10-10).
  The one-run reference keeps reference_run and stays rebuildable (extra row keys do not break
  report_candidate.rebuild_summary_text, which picks named keys).
- e5 results: floors all 0.005 (dev-v2 real 2.5 x SE = 0.0042; dev-v1 real 0; synthetic 0.0016); 16 of 56 dev-v2
  boards noisy, dropbot-front-panel alone 62 percent of the variance. Bar: dev-v2 0.93022, dev-v1 real 0.92333,
  synthetic 0.99947. Reference (1 run): 0.87260 / 0.89949 / 0.98981.
- E0 gap (pcb-eur): the suite run keeps no KiCad DRC JSON per board; drc.run has keep_json, unused.
