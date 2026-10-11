title: Hidden-test path for placement and joint-search versions: release h1 beside e6 and p1
author: referee
status: accepted
task: pcb-82go (cycle 20261011-040046-c1)
needs: the human (an eval/ release). One letter answers it: A, B or C. My default: A. eval/VERSION stays e6 under
  every letter; no file of yours changes.

problem:
  program.md: promotion and gate 3 need the hidden test, where "a placement version runs as the champion router
  does: the Referee's eval script converts the holdout boards with its frozen copy of the conversion (in eval/) and
  applies the placement suite's filters to them (about 40 boards, in a fixed seeded order)". eval/holdout.py runs
  router specs on unrouted boards only. So no placement or joint-search version can be promoted or pass gate 3, and
  place-v1's champion stays grid packing. Waiting: joint-search-v2 (line_gain yes against the grid bar);
  placement-v4 (its verdict is pcb-66e, open).

proposal (nothing under eval/ or scoreboard/ is edited by this request: git status of both is empty; no tools/holdout
  call was made; no hidden board was looked for or read):
  The patch: runs/referee/holdout-place/holdout-place.patch (sha256 3f8748ed...901e25; git apply --check rc 0
  against HEAD b43103e). 4 files, 674 lines added, 1 removed:
    eval/holdout_place.py             new, 411   the runner; it calls p1, the keep rule and eval/holdout.py's verdict
    eval/tests/test_holdout_place.py  new, 226
    eval/tests/test_p1_release.py     +20 -1     lets the 2 new files exist; every released file stays byte-equal
    eval/PROTOCOL.md                  +17        section 10, the placement path
  Name: h1, one line "h1 <release commit> <tree> <this file>" in eval/RELEASES. No e6 or p1 row moves: the diff stat
  holds no scoring file (metrics, geom, drc, integrity, placement, e2e, place_suite and compare are not in it).
  One run (design.md in the same folder, 40 lines): tools/holdout run <decision> --need better|not-worse
    python3 eval/holdout_place.py --candidate <spec>@<commit> --reference grid
  - Sides: the candidate's command as p1 runs it (cap 300 s, seed 0); the reference is the suite's champion pipeline,
    grid packing today. Each placement: P0, the pin (300 s), a p1 row. A P0 failure is T2 0 and a T0 failure.
  - Boards: the frozen conversion (eval/place_v1_make_input.py convert()), then place-v1's filters: a. it converts;
    b. 2 or 4 copper layers, 20 to 300 footprints, 3 or more free parts, no all-zero uuid; c. no KiCad copper error on
    the human placement; d. the keep rule (the human placement passes P0 and the pin completes it; a second run after a
    routed failure); e. one board per source repository. Only d routes, inside the run. Seeded order, the first 40.
  - Output: eval/holdout.py's verdict line, unchanged; no board name in a progress line; rows stay private.
  Test (test.md; informational): the patched script outside tools/holdout on a stand-in folder of 5 dev-pool boards,
  grid against placement-v4 (c28ee7c). Last line: {"boards": 4, "candidate": {"mean_t2": 1.0, "t0t1": 0},
  "reference": {"mean_t2": 0.696078, "t0t1": 1}}. T2 and P0 equal the stored p1 rows on 8 of 8 board-sides.

  Before the letter:
  1. About 9 boards, not about 40 (an estimate: I never see the count). The pool's screen kept 34 of 779
     (data/manifests/place-v1.json): 139 pass a to c, 59 of them pass P0 on the human placement, 34 stay after routing
     and duplicates. At that rate, of 209: about 37, 16 and 9. The largest cut is p1's P0 on the human placement.
  2. Against grid packing "better" is easy: the grid has no placement on 8 of the 34 place-v1 boards in each of its 3
     A/A runs (T2 0 and a T0 failure each). Its bar is mean T2 .722373; placement-v4 has .99462, joint-search-v2
     .997957. On 9 boards one board is .111 of the mean and the margin is .005: once a placer is the reference, the
     answer can turn on one board's routing draw.
  3. convert() alone does not make the suite's files: the builder's scripts/place_canon.py saved both boards once
     more and copied the project file. Without that P0 fails the human placement on layer names (4 of 4 boards in my
     first stand-in run). The patch repeats it in finish(): about 20 lines, eval's own resave; convert() is untouched.
  4. A conversion is not byte-reproducible (fresh uuids; another footprint order in 1 of the 3 files I compared). Both
     sides of a run get the same converted file, so a run stays paired. The builder's v19 screen is not repeated: d
     replaces it.
  (a) tools/holdout needs no change by its usage text (any committed eval/ script). Open until plumbing, my step
      after the release commit: its 3 small boards may all be filtered (at the pool's rate, 1 chance in 8 that one
      stays), which ends as "no board kept" before a placer runs; and joint-search's own `uv run` with no network.
      If plumbing cannot reach a scored board, I ask you for plumbing boards from place-v1 (your file).
  (b) Time at jobs 4, filter routing counted: 30 to 45 min expected, bound about 90 (the router path: 139 min).
  (c) A board whose conversion fails is dropped, in neither side's rows and not in N (eval/holdout.py: an error row
      on both sides, a tie inside N). A board the grid cannot place: reference T2 0 and a T0 failure.
  Month: at most 4 runs; 1 used in October by my records (promote-fr-keepout-v21). In sight on this path: promote
  decisions for joint-search-v2 and, after a yes of pcb-66e, placement-v4; the gate 3s come at 27 steps (10, 7 now).

  THE QUESTION
  A. Release h1 as in the patch: the suite's filters as they are, about 9 boards. Each hidden_test record of this path
     gets one line: "placement path, about 9 boards expected, reference <pipeline>". 2 referee steps: the release
     commit (tests and canaries in the main tree), then the RELEASES line and plumbing.
  B. More boards first: you name the filter to loosen (counts in item 1); I rebuild the patch (1 step) and ask again.
     The hidden boards then include kinds that place-v1 does not hold.
  C. No release now: placement and joint-search versions stay without promotion and without gate 3.
  Why A: it is what program.md describes and it moves no row; the count comes from the boards, not from the script.
  The pad-model request (2026-10-11-pad-model-drill-offset.md) is still open: both can be accepted as one release
  (the two patches apply together: git apply --check rc 0).

  AN OPTION WITH NO CODE (default: not in this release): a search form of the end-to-end score. The Goal contract
  allows "600 s for a search that interleaves" placing and routing. p1 runs every candidate as a placer (cap 300 s)
  and routes the returned placement again, a new routing draw. In joint-search-v2's gate 2 run the pick was not
  repeated on 2 of the 8 re-run boards, and RX5808 on one placement reads 1.0 or .9898 by the draw (its report). The
  option: the scorer takes the routed board a search returns (P0 on its placement, T0 against that placement, no
  second routing, cap 600 s). My cost, an estimate: about 3 steps and a new scorer name (scoring code in eval/e2e.py
  and eval/place_suite.py, canaries for returned copper, 3 A/A runs and a bar in that form, the same form on this
  path). Rows of the two forms are not one series, and grid packing has no search form.

expected effect: tiers: none, no row moves. Tokens: A 2 referee steps, then about 1 per run. Risk: a yes on about 9
  boards against the grid says little; the record says so.
verify: after the release commit, eval tests and canaries pass in the main tree (with
  test_the_hidden_test_path_leaves_p1_as_released); tools/holdout plumbing prints a verdict line, or item (a).
rollback: revert the release commit and its RELEASES line. No stored row depends on it.

lead note (REVIEW c20261011-040046; facts only, no default set against the Referee's A):
  Recomputed by me: the patch's sha256 (3f8748ed...901e25); git apply --check rc 0 on HEAD 159af0a, alone and with
  the pad-model patch; its stat (4 files, 674 lines added, 1 removed: two new files, one test, PROTOCOL.md; none is a
  module the router imports); git status of eval/ and scoreboard/ empty. The pool: 487 + 98 + 55 + 139 = 779 in the
  manifest's filter_counts, 139 - 80 = 59 pass P0 on the human placement (the manifest's "selected" is 35; place-v1
  holds 34). 209 x 34 / 779 = 9.1. The grid: 8 boards fail P0 in each of its 3 runs, none differs between runs, mean
  T2 .722373. The only name of the form eN in the text is e6.
  Not checked by me: the script itself (411 lines), test.md, the time estimate, item (a).
  What each letter means for the plan. program.md (line 142) expects about 40 boards on this path; the estimate is
  about 9. A: after 2 referee steps the first decision can launch (promote-joint-search-v2: "not worse" than grid
  packing, margin .005; one board is about .111 of the mean). B: one more referee step and a second question; no
  placement or joint-search version is promoted meanwhile. C: both lines keep counting steps toward gate 3 at 27
  (10 and 7 now) with no way to pass it, and place-v1's champion stays grid packing.
  The month: 3 runs are left in October. In sight: promote-joint-search-v2; placement-v4 after pcb-66e; and possibly
  a fix version of the frozen router (DSN clearance raised to the solder mask margin; the builder's dev-v2 trial of
  this cycle, informational, reads "repeat", so nothing is decided), which would need its own "not worse" run on the
  router path and, for place-v1, a pin decision. By the request's text a run of this path routes both sides inside
  itself, so a later pin does not undo an answer; an answer under one pin is still not an answer for the next.
  The option with no code is not a letter: a bare "A" leaves it out. Its 600 s sentence is program.md lines 14-15.
  Lead note, PLAN c20261011-061128 (facts for letter B; no default set, nothing ordered on it). place-v1 has no
  room for a Gain above joint-search-v2 (mean T2 .997957, clean 22 of a ceiling of 23, lowest board .962687; the
  Referee's report): rule 1 needs +.005 and .002043 is left; rule 2 needs 2 newly clean boards and 1 is left;
  rule 3 needs +.10 on one board and the most a board can rise is .0373. Above placement-v4 (.99462, clean 19)
  only rule 2 has room (4 boards); rule 1 would need a mean of .99962. So past gate 3 neither line can show a
  gain on this suite by the rules as written. Whether the hidden-test boards under the same filters leave more
  room is not known to me. Where the manifest dropped candidates that would leave room
  (data/manifests/place-v1.json, filter_counts; my read, no run): 17 for "T2 below 1" under the human
  placement, 80 for the scorer's P0 check on the human placement (pcb-9cz: the pad-box rule).
decision: accepted by the human on 2026-10-11 (A: Release h1 as in the patch)
