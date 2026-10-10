---
name: noise-floor-files
description: How the e5 noise floors were built (A/A runs, SE formula, generator location) and what to check before publishing a noise file
metadata:
  type: project
---

Generators of published scoreboard files live in scoreboard/tools/ with a test in scoreboard/tests/, never in
runs/referee/ (runs/ is git-ignored, so a `generated_by` path there cannot be reproduced from the repository).
Job plans, spec copies and job records may stay under runs/referee/<topic>/ (run artifacts).

**Why:** on 2026-10-09 (pcb-2mc step 3) the first draft of the noise script sat in runs/referee/e5-aa/ like the e3
prior art; `git ls-files runs/referee/e5-aa` was empty. Moved to scoreboard/tools/noise_e5.py before publishing.

**How to apply:** for the next noise floor (any evaluator, suite or champion change):
- A/A runs through eval/jobs/aa_runs.py job plans (release worktree, CPUs 0-7,16-23, one spec copy and id per run,
  cpu_wrap prefix); a new reference spec comes from `git show <release commit>:eval/baselines/<spec>.json`
  (runs/referee/e5-aa/make_fr250.py is the pattern). Dry run must print "problems": [] before the bare launch.
- scoreboard/tools/noise_e5.py is hard-wired to e5 (RUN_IDS, SUITES, RECORDS at the top): copy or parametrise it.
  It checks evaluator, release commit, canary gate, router commit, same boards and inputs across runs, and writes
  nothing when a check fails.
- SE = sqrt(2 x sum of board variances) / n with the sample sd (ddof 1); cross-check sqrt(2) x sd of run means.
  Decide the primary formula before looking at the numbers.
- Before publishing, list: censored rows, boards at or over the budget, capped DRC types (which are error types,
  and whether unconnected/short/clearance is among them), each run's load from the job record, and the board that
  carries most of the variance (with the SE without it). See [[kicad-cli-drc-quirks]] and [[seed-spread-check]].
- e5 result: all three floors at the 0.005 minimum (dev-v2 real 2.5 x SE = 0.0042; dev-v1 real 0; synthetic
  0.0016). 16 of 56 dev-v2 boards are noisy; dropbot-front-panel alone is 62 percent of the variance.
- E0 gap (pcb-eur): the suite run keeps no KiCad DRC JSON per board; drc.run has keep_json, unused.
