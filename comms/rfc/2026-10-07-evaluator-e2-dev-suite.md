title: Evaluator release e2 = e1 + the dev suite (dev-v1) + the zone refill op
author: referee
status: accepted
bead: pcb-lp6 (cycle 20261007-215321-c1)

problem: PROTOCOL §6 lets only a `dev` suite promote. e1 has smoke only, so every candidate so far ends
  "inconclusive (promotion needs the dev suite)" (fr-keepout, pcb-yr5). eval/ also already differs from the
  e1 release 9b30057 by the refill op (8b15f48, pcb-4lb), so every run since then is informational.

proposal:
  - eval/suites/dev.json (dev-v1, sha256 47165fa1a8b1dbde336e5ff46840f6aeda6ed6e697cbe6e5160bb21081ee605f),
    built by eval/suites/make_dev.py. The selection rule is in its docstring: the build is deterministic
    (each board is built twice and must give identical hashes), the board parses, 0 input DRC errors under
    metrics.POLICY, no duplicate inputs, families disjoint from smoke-v1, no test-set source. Budget is the
    same as smoke-v1: 300 s/board, 3 seeds if the router is stochastic.
  - Boards: 97 = synth-planted-v0 90 (L0 30 / L1 30 / L2 30) + 7 GitHub boards (LibreSolar/bms-c1 1 L4;
    opulo-inc/lumenpnp 3 L2; scottbez1/smartknob 1 L3; scottbez1/splitflap 2: 1 L2, 1 L3). By level:
    L0 30, L1 30, L2 34, L3 2, L4 1. 1386 required connections in total. Excluded: 0.
    Survey (runs/referee/survey-dev.jsonl): every candidate has 0 input DRC errors and a clean_pass reference.
  - Reproducible: two runs of `uv run python -m eval.suites.make_dev` (45 s each) wrote byte-identical
    dev.json files (cmp; same sha256 as above). This needs pcb-rkq (seeded footprint-property uuids in the
    synthetic generator, closed). Before pcb-rkq, all 90 synthetic boards built differently on every run.
  - eval/ changes since e1 (9b30057), all included in e2: eval/kicad_py.py refill op + eval/tests/test_kicad_py.py
    (8b15f48); eval/suites/make_dev.py + eval/tests/test_make_dev.py; eval/suites/dev.json; eval/RELEASES.
    No change to tiers, metrics.POLICY, compare or decide.
    Added after filing (pcb-jko, cycle 20261008-005205-c1; score-neutral, also in e2): a sys.path bootstrap in
    eval/run_suite.py so `python eval/run_suite.py` equals `python -m eval.run_suite` (tools/gpu-run starts
    scripts only); eval/jobs/score_release.py (detached entry for scoreboard/tools/score_release.py, refuses when
    scoreboard/tools/ is uncommitted); eval/tests/test_entrypoints.py.
  - After approval, the release commit (referee): metrics.EVALUATOR "e2", PROTOCOL header and §4/§9 (dev listed,
    known limits below), RELEASES line. Then null-router and Freerouting baselines on dev through tools/gpu-run
    (worst case 97 x 300 s, about 8 h per Freerouting seed), and the champion (null-router) re-scored on smoke and
    dev under e2.
  Questions for the human:
  1. 90 of the 97 boards come from one synthetic family; the GitHub harvest (pcb-vlw) gave 7 boards against a
     target of 20+. The bootstrap resamples boards, so a promotion rests mostly on planted synthetic boards.
     Accept that for e2 and add an informational per-family breakdown to reports? Or require a GitHub-only
     interval as well (that is a protocol change)?
  2. Sources are data/boards/<id>/reference.kicad_pcb, git-ignored (.gitignore:/data/boards/) and owned by the
     builder. The manifest stores absolute paths into the main tree so release worktrees can read them. If a
     source is regenerated or lost, every dev run fails closed on the hash check. Keep that, or track frozen
     copies (5.1 MB for all 97) under eval/suites/?
  3. The 3 T3-only GitHub boards (github-v0-t3only.json) are not candidates: their clones were deleted. Their DRC
     types (footprint_type_mismatch, padstack, copper_edge_clearance, courtyards_overlap) mostly survive
     stripping, so they would probably fail the input rule anyway (not checked: the files are gone).

expected effect: promotions become possible on dev. No change to tiers, compare or decide, so e1 smoke numbers
  keep their meaning. Risk: synthetic-heavy dev (question 1).

verify: the canary tests pass (eval/tests/test_canaries.py, 17 canaries, part of `uv run pytest eval`: passing
  at this step); `uv run python -m eval.suites.build dev` checks every hash; make_dev reproduces dev.json
  byte-for-byte; eval tests pass (done at this step: tools/q uv run pytest -q eval, exit 0, no skips in
  test_make_dev.py); baselines are published with status e2.

rollback: delete the e2 line from eval/RELEASES and set eval/VERSION back to e1; dev reports are then void.

lead recommendation (review, cycle 20261007-215321-c1): approve e2.
  1. Accept the synthetic-heavy dev for e2. Add an informational synth vs GitHub breakdown to reports. Don't add a
     GitHub-only interval yet. More GitHub boards and synthetic L3+ come after e2 and go into a later suite version.
  2. Track frozen copies under eval/suites/ (5.1 MB). pcb-rkq just changed all 90 synthetic hashes, so builder
     regeneration is a real risk. Fail-closed is safe, but every regeneration would void dev.
  3. No action needed.
decision: accepted by the human on 2026-10-08
