---
name: noise-floor-files
description: How the e5 and e6 noise floors and the e5 champion bar/reference rows were built (A/A runs, SE formula, generators noise_e5/noise_e6/rows_e5, evaluator-rule pitfalls, load-beside-a-run check) and what to check before publishing either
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
- e6 floors (pcb-npg step 2, 2026-10-10; 33 tool calls): scoreboard/tools/noise_e6.py does NOT copy noise_e5.py. It
  loads it as a private module (importlib spec_from_file_location under another name, constants set on that
  instance, so test_noise_e5 keeps its e5 globals) and adds the evaluator check, error rows with messages
  (stop_before_step_3), cpu.json timing per board and the BESIDE windows. For the next release or champion: copy
  noise_e6.py's constants block (RELEASE.., RUN_IDS, RECORD_DIR, JOB, REPORT, BESIDE) or parametrise it; try the
  same pattern for rows_e5.py in step 3. Run pinned: `python3 runs/referee/pin.py uv run python
  scoreboard/tools/noise_e6.py --check`.
- e6 results (v21): dev-v2 real SE 0.002058, floor 0.005145 (the first floor above the 0.005 minimum); run means
  0.952366 / 0.949653 / 0.950863; 14 noisy, 3 clean flips; NRC2016_usb_sio 42 percent of the variance. dev-v1 real
  0.982871 and synthetic 1.0, no board moved, floors 0.005. No error row, T0 failure or censored row.
- Load window INSIDE a run (pcb-y6d, 2026-10-10): noise_e6.py has LOAD_WINDOWS, load_window() and
  load_window_section(): window boards = that run's cpu.json load_start[0] or load_end[0] above 6; the block goes
  into the noise JSON (additions only) and the report. A rule "row within 10 s of the 300 s budget" selects NOTHING
  for fr-keepout: the router stops by itself at about 275 s (candidate.log total_s + fallback.end_left_s), and its
  deadline-bound rows are 240 to 265 s. Say so before the lead fixes such a rule; the script's wider list (within
  60 s) with the log counters len(reroute.rounds) and fallback.after[1] (connections left before the cleanup) is
  the usable one. Report both readings when the written rule is empty; never pick one.
  `noise_e6.py --check` does not render the report (report() runs only on write): a report change is covered by
  scoreboard/tests/test_noise_e6_load_window.py (published section = fresh rendering of the JSON block). The step
  took 36 tool calls against a budget of 28: ask for 35 when a step edits a generator.
- e6 bar (pcb-npg step 3, 2026-10-11; 42 tool calls): scoreboard/tools/rows_e6.py loads rows_e5.py as a private
  module (same pattern as noise_e6; champ_file/ref_file are set on the instance too) and uses its build_champion
  unchanged; it has its own build_reference, champions() and report(). For the next release or champion: copy its
  constants block; EXPECTED = the noise file's mean of run means to 5 decimals. A second publish must write the same
  bytes (sha256sum to runs/referee/<topic>/rows_sha1.txt, then sha256sum -c).
- A reference with no run under the new release = a RE-SCORE: `tiers_rescore.py --run <old run> --suite <folder>
  --out <dir> --expect-evaluator eN --expect-cap N` (153 boards in 200 s; per board the cut tiers are the last
  `{"name"` line of <out>/<board>/child.log; table.json has equal_stored and sha_ok). Publish it with status
  "re-score", no summary_sha256, no meta, no reference_run, and the rule "a row may differ only where the old
  release had an error row". e6: 152 of 153 equal; Horticulture .928144 (32 rounds); reference dev-v2 .889175.
- Moving champions.json to a new block breaks tests that read the live block: test_rows_e5 now walks `previous`
  until evaluator == "e5" (e5_block()); do the same for test_rows_e6 at the next release. bar_pairing and
  verdict_rerun need release_commit (the FULL sha = runs' eval_commit), champion_runs(+sha256), champion_results,
  noise. smoke-v1 was left at v16/e3 (lead task pcb-gx06).
- e6 bar values: dev-v2 real .950961, clean in all 3 runs 15 of 56; dev-v1 real .982871; synthetic 1.0.
- "Did load beside a run matter" check: a split "noisy inside the window against outside" only says which boards
  sit there (the window is a slice of the suite order, the same boards in every run). The fair reading is, on the
  window's boards, how often each run is the odd one out (run k differs, the other two agree), plus mean T2, wall
  and CPU seconds per run on those boards. aa1's routing window: 3 / 1 / 3, so run 1 did not stand apart.
