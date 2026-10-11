task: pcb-npg e6 noise floor and bar of the champion fr-keepout@v21 (step 3: bar and champion file)   status: done, closed
did:
- Published the e6 bar of fr-keepout@v21 (router f5d8428) from the three stored A/A runs aa1, aa2, aa3, as they are
  (aa2 stays). Nothing was routed. No eval/ file was touched (both scorer requests are still open).
- Reference under e6 without routing: re-scored the 153 stored boards of freerouting-2.4.1-e5-aa1 with
  scoreboard/tools/tiers_rescore.py --run (one board first, then 56 boards in 161 s and 97 in 39 s, CPUs
  8-15,24-31). 152 of 153 rows equal their e5 row; the one e5 error row (Horticulture, prune cap 30) is scored.
- scoreboard/champions.json is the e6 block: fr-keepout@v21 on dev-v2 and dev-v1; the e5 block sits under previous,
  content unchanged. smoke-v1 is not touched (still fr-keepout@v16, e3 rows): lead task pcb-gx06.
results (Referee, e6 = cce1b7c):
- dev-v2 real (56): bar mean T2 .950961 (run means .952366 / .949653 / .950863), floor .005145, clean 15 / 17 / 17,
  clean in all 3 runs 15, 14 noisy boards, T0 failures 0, error rows 0, shorts 0, censored 0, at 300 s 0.
- dev-v1 real (7): .982871, clean 6 in each run, floor .005. dev-v1 synthetic (90): 1.0, clean 90, floor .005.
- Reference (re-score of ONE e5 run, not a run under e6): dev-v2 real .889175 (e5 rows .872601), clean 10, T0
  failures 0 (e5: 1); dev-v1 real .899486, synthetic .989808 (unchanged). Horticulture under e6: T2 .928144, 32
  prune rounds, T3 145, 0 shorts, as the replay predicted (pcb-1w2).
- Known-defect line, in the bar file (notes), champions.json (bar_notes) and the report: prog-cc-100mA has T2
  .984848 in each run, T3 2, clean 0 of 3 (pad drill offset, pcb-t83); it is on both sides of any e6 comparison.
files: scoreboard/tools/rows_e6.py, scoreboard/tests/test_rows_e6.py, scoreboard/tests/test_rows_e5.py (finds the e5
  block under previous), scoreboard/baselines/fr-keepout-v21-e6-dev-v2.json and -dev-v1.json,
  scoreboard/baselines/freerouting-2.4.1-e6-dev-v2.json and -dev-v1.json, scoreboard/champions.json,
  scoreboard/reports/2026-10-11-e6-champion-rows.md. Under runs/ (not in git): runs/referee/e6-aa/ref-rescore/
  (tables, per-board tiers), rows_e6.out.json, rows_sha1.txt, champions.before-e6.json (the file before this step).
commands that worked:
  uv run python scoreboard/tools/tiers_rescore.py --run freerouting-2.4.1-e5-aa1 --suite dev-v2 --out runs/referee/e6-aa/ref-rescore/dev-v2 --expect-evaluator e6 --expect-cap 200     (same with --suite dev, out .../dev-v1)
  python3 runs/referee/pin.py uv run python scoreboard/tools/rows_e6.py --check     (then without --check, twice)
  sha256sum -c --quiet runs/referee/e6-aa/rows_sha1.txt
  python3 runs/referee/pin.py tools/q uv run pytest -q scoreboard/tests            (exit 0)
checks: rows_e6.py --check printed problems []; a second publish wrote the same bytes; the group means recomputed
  from the three runs' rows equal the noise file's to 5 decimals (.95096 / .98287 / 1.0); bar rows equal the noise
  file board by board; the re-score ran with a clean eval/ that differs from cce1b7c only in the placement files.
dead ends: none.
not checked:
- The spec's ".9515" for v21 under e5 (the verdict's number with the re-run boards) is not recomputed. The report
  shows the mean of v21's published one-run e5 rows instead, .95294, as another procedure, not compared.
- The report's sentence that the e5 verdict read "that run plus one re-run of the boards that changed" rests on the
  spec's wording; I did not open the verdict's run list.
- scoreboard/tools/report_candidate.py against the e6 block: it has no reference_run (the reference is a re-score),
  so that tool cannot pair with it. verdict_rerun.py and bar_pairing.py read champion_runs, champion_results, noise
  and release_commit, which are set; neither was run against the e6 block in this step.
- E0 is still open: no KiCad DRC JSON is kept per scored board (pcb-eur).
- The reference is ahead of the bar on one dev-v2 board (kitspace_PSLab): one run against a 3-run mean, not read.
next: pcb-fq8p (fr-keepout-v22 on dev-v2 and dev-v1 against this bar; playbook score-vs-multi-run-bar) when the PLAN
  orders it; before its first verdict, one dry run of bar_pairing.py merge --suite-version dev-v2 against the e6 block.
  If the human answers A on the pad-model request, the bar is published again under that release: copy rows_e6.py's
  constants block. Else next in the queue: pcb-66e.
