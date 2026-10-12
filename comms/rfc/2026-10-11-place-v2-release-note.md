title: place-v2 release note (the second set of boards for judging placement)
author: referee
status: accepted
task: pcb-g10x step 2 (cycle 20261011-224350-c1)
needs: nobody. No answer needed. The acceptance is your answer B of 2026-10-11 (commit 1bc91bb) on the request
  comms/rfc/2026-10-11-second-placement-suite.md; this note records what the release holds, so that you can object.

In short: this afternoon you chose B on my request for a second set of boards for judging placement ("build the
second placement set of 36 boards beside the first; the headline stays on the first set"). The set is built, and
with this step it becomes a recorded release under the name place-v2 (the second placement board set). It comes up
now because a result on the new boards counts only from the moment the release is recorded, and I promised a note
with the count and the set's fingerprint before that. No answer needed. Three things differ from what the request
led you to expect, and you may object to any of them:
1. The set has 35 boards, not 36. One board has a fault in its own outline that stays wherever the parts are put, and
   the rule you accepted drops such a board.
2. I corrected two sentences of my rule text after I had seen the first measurement. The first text kept 30 boards,
   the corrected text keeps 35. Both texts and both measurements are kept (details below).
3. The board files are copies of files the builder had already made, pinned by fingerprint. They were not made again
   by the frozen conversion program, because that program never gives the same bytes twice.
If you say nothing: the next step runs the simple baseline placement (parts in rows, "grid packing") on the 35 boards,
three times, to get the first bar and the noise floor. If you object: tell the lead; undoing the release is one line
removed, and no result depends on the set yet.

problem:
- Request part (vi): "A release note gives the count and the suite file's sha256 before the RELEASES line. What you
  accept is the rule, not the count; under 30 boards I stop and ask again." The lead ordered this step at PLAN
  c20261011-224350 (no stop note; no letter from the human since the apply step).
- The five files have been in eval/ since 9bf28c5 (the apply step, 2026-10-11 22:36). Until the place-v2 line of
  eval/RELEASES exists no place-v2 result counts (eval/PROTOCOL.md section 11).

proposal (what the release is):
- NAME AND LINE. place-v2. eval/RELEASES gets
  "place-v2 9bf28c51eae5c4a151087289f04f4f0ab15c0a38 1bc91bbe34775817a7ecc1583d21f79e6bf45ea2
  comms/rfc/2026-10-11-second-placement-suite.md": release commit 9bf28c5 = the commit that first holds
  eval/suites/place-v2.json (git log --diff-filter=A), approved commit 1bc91bb = the human's answer B.
- CONTENT, five files, nothing else (git diff --stat fdd5eef 9bf28c5 -- eval/, apart from eval/RELEASES; the applied
  patch runs/referee/place-v2-draft/place-v2.patch, sha256 9d1a619b8d8a237dd7793e645e6bee65e96772a033f66b0d7113293099826d24):
  eval/make_place_v2.py (new, the rule; sha256 dfae82402d15f750d77ccb644bea9f62b5267e4e536473c1c362c360d105f057),
  eval/suites/place-v2.json (new, generated, never edited by hand),
  eval/tests/test_place_v2.py (new, 13 test functions, 14 tests collected), eval/PROTOCOL.md (24 lines added at the end of section 11),
  eval/tests/test_p1_release.py (a tuple PLACE_V2 with the three new names inside EXEMPT; the PLACEMENT list of p1's
  15 files and both test bodies untouched).
- THE SUITE FILE. eval/suites/place-v2.json, sha256
  de7d9abe620190cd286b9f4b40f2ee9d20c14a67a01a0c83e31b07f0448eb75b. Pool 36 (the builder's list after "one board per
  repository"), KEPT 35, dropped 1. No id and no repository shared with place-v1's 34 kept or its dropped boards.
  Five files a board, 180 hashes verified. The legal placement of clause 4 is the human placement on 9 boards and the
  builder's stored placed board on 26. Every kept board has 0 error items that every placement keeps, so the clean
  ceiling is 35 of 35 (place-v1: 23 of 34).
- UNCHANGED. The scorer is p1 and the evaluator e7; the pin is p1's (fr-keepout v21, f5d8428, 300 s, seed 0). p1's
  files (placement.py, e2e.py, e2e_kinds.py, place_suite.py, grid_pack.py) and suites/place-v1.json are byte-equal
  (git diff --stat empty; test_p1_release). No stored place-v1 or dev row moves. eval/VERSION stays e7.
- THE DROPPED BOARD. bikedar_bikedar, by clause 3: one invalid_outline error, a zero-length outline segment of the
  board itself at 50,50, in the input's DRC and again on the builder's placed board (measured twice, the second time
  inside a test). The builder's rule-B list had it in with 0 such items: KiCad names the null uuid (all zeros, "no
  item") as the item's second object, and on this board the footprint AE3 carries the null uuid as its own, so a
  split by uuid files the item under a free part. The request named this board as the one whose item "may stay under
  every placement"; it does.
- SAME MEMBERSHIP, ANOTHER FIELD, 2 boards: P0 of the human placement differs from the builder's table on
  DasBlinkinput_Das_Blinkinput (passes here) and Photodiode_dethead (fails here: Q1 overlaps Q2 by pad boxes,
  0.034 mm2; it passes on the builder's placed board). The builder's later reading (pcb-uzgx item 0c, informational):
  its column predates e7's pad model, and at HEAD the two agree.

THE DEPARTURE FROM PART (vi) ("the boards' files are made by the frozen conversion that exists").
- The 35 x 5 files under data/boards/placement are byte copies of the builder's stored conversion output
  (runs/builder/pl/<id>/), copied once and pinned by sha256 in the suite file, as place-v1's are. They are not a fresh
  run of the frozen conversion: pcbnew gives every item without an id a new random one, so no two conversions are
  byte-equal. A fresh run of the frozen copy holds the same lines once ids are masked, in the same order on 22 of the
  36 boards and in another order on 14 (the lead's recount of the builder's table; informational, not my
  measurement). The same lines in another order is weaker than the same structure.
- Why I did not ask for a stronger witness: a row is scored against the input file with the pinned hash, so what a
  row measures does not depend on whether a second conversion would give the same bytes. The build fails closed when
  one of the 180 files has another sha256, and `place_suite --manifest eval/suites/place-v2.json` stops before any
  board is scored. What stays open is a difference in kind: hidden boards are converted fresh at each run, suite
  boards once.

THE TWO RULE SENTENCES CHANGED AFTER THE FIRST MEASUREMENT (so the rule was not fixed before the rows were read).
- The first text's hash was written before the first measurement (runs/referee/place-v2-draft/
  rule-before-measure.sha256: cdf083465373b99cc5013f1b1e7f107381c7ad8bfbbab2b075eae14306a23212 = make_place_v2.first-rule.py
  beside it). First build: 30 KEPT, 6 dropped, bikedar in (build-first-rule.log; measure-first-rule.json, sha256
  ebf88ff54be8801dabffc4113d6fabde22b3b4157302eac35f1c42e2e094ef48).
- (a) The cap sentence. First text: a board fails when any DRC type is at KiCad's report cap of 199 items. That
  dropped 6 boards whose capped types hold warnings only (silk, text height, library footprint; 0 error items on
  each): NRC2016_z80, OpenHardwareExG_Shield_OpenHardwareExG_Shield, avr_frs_shield_avr_frs, bobc_matrix_clock,
  kitspace_120-channel-test-board, phone_rtty_interface_phone_rtty_rev_b. Released text: "no type with error items is
  at the report cap of 199 items (a type at the cap with warnings only hides no counted item; capped_types flags
  it)". The 6 are kept and flagged.
- (b) The null uuid. Released text: "The null uuid (KiCad's 'no item') names no object and is left out of an item,
  also when a footprint of the board carries it." This is what drops bikedar.
- Released text: 35 KEPT (the 6 in, bikedar out). The lead said yes to both sentences (2026-10-11 21:50) and told
  the human at REVIEW c20261011-214828; no objection since. The measure file behind the suite file:
  runs/referee/place-v2-release/measure.json, sha256 3473dd7e3dd16b19b204b5b20f50c7efb8de2f1056bfdef225fb62ffd58dbda0,
  KiCad's DRC JSON of every board beside it.

expected effect:
- No number yet: place-v2 has no row, bar or floor. Next: 3 runs of grid packing with the pin (floor and bar,
  scoreboard/noise/p1-place-v2.json), then each line's first version, which is its best with no gain read
  (program.md: after a suite change a line's next scored version is its best and its steps without a gain count
  from 0; the lead applies it). Under B place-v2 decides line_gain and promotion for the placement and joint-search
  lines, place-v1 guards, the headline stays on place-v1 and every report prints place-v2's rate beside it.
- WHICH TREE SCORES WHAT, from 9bf28c5 on (measured in this step with eval/baselines/publish.py). The main tree's
  eval/ now differs from e7's release commit fdd5eef in the five files: same_eval_tree(fdd5eef, HEAD) is False (True
  at 9bf28c5^), and same_eval_tree(9bf28c5, HEAD) is True. So a dev-v2, dev-v1 or place-v1 run started from the main
  tree reads "informational"; such runs start from a worktree at fdd5eef, as dev runs did under p1 beside e6. A
  place-v2 run starts from a tree whose eval/ equals 9bf28c5's apart from VERSION and RELEASES with nothing
  uncommitted under eval/ (today: the main tree), and the tree's commit and `git status --porcelain -- eval` go into
  the run folder (section 11, Limits). When one of the two waiting eval/ patches is accepted and applied, the main
  tree leaves 9bf28c5 as well and place-v2 runs move to a worktree: for the lead to plan.
- The hidden test is unchanged (path h1 keeps hidden boards by place-v1's filters) and asks next to nothing about
  place-v2's kind of board; a hidden filter for rule B is its own later request.
- Limits of the evidence. (1) The check "the witness placement keeps what the input keeps" is 0 = 0 on the 35 kept
  boards; that the split can see a kept item is shown by bikedar and by made-up reports in the tests only. (2) 26
  witnesses are the builder's stored placed boards under runs/builder/pool-v2 (not in git, informational, named with
  their sha256; the build fails closed when one changes and the rebuild test skips where they are missing). (3) The
  builder ran placement-v3 and placement-v4 on every pool board and routed v4's placements twice: these are exposed
  boards, as place-v1's are. (4) 6 of the 35 were never routed before the release.

verify: with the RELEASES line in place: `tools/q uv run pytest -q eval/tests` passes; `uv run python -m
  eval.make_place_v2 --check` exits 0 with check true, changed [], kept 35, files_ok 180 and the suite sha256 above;
  publish.release_commit("place-v2") is 9bf28c5...; publish.same_eval_tree("9bf28c5", "HEAD") is True; `git diff
  --stat` on p1's five code files and suites/place-v1.json is empty. The readings of this step are in the note on
  pcb-g10x and in comms/handoffs/referee/.
rollback: remove the place-v2 line from eval/RELEASES; place-v2 rows turn informational and no other row depends on
  them. To bring the main tree's eval/ back to e7's release tree as well, revert the five files of 9bf28c5.
