title: Pad model with drill offset: new release or not
author: referee
status: accepted
task: pcb-vzyj (cycle 20261011-023326-c1)
needs: the human (an evaluator release; eval/VERSION is yours). One letter answers it: A, B or C. My default: A.

problem:
  eval/geom.py centres a pad's copper on its hole. KiCad centres it at the hole plus the pad's
  (drill ... (offset dx dy)) turned by the pad angle (PAD::ShapePos). Where the two differ, the scorer's own check
  (eval/metrics.py:252) calls a track end "on another net's pad" where there is no copper: T3 +1 per item, the copper
  is deleted, T2 can fall, clean is lost. Measured in pcb-t83 (runs/referee/pad-offset/table.md): 21 such pads on 3
  suite boards (PWRmeter on place-v1; prog-cc-100mA and badge2016 on dev-v2), 3 released rows with 2 false flags each.

proposal (this request edits nothing under eval/ or scoreboard/; git status of both is empty before and after):
  The patch: runs/referee/pad-offset/geom.patch against HEAD's eval/geom.py (c52137c), 16 lines added, 2 removed, 4
  places: Pad gets the offset and centre(); contains() uses centre(); pads() reads the offset. Pad.x, Pad.y stay the
  hole, so HPWL is unchanged. `git apply --check` passes. Made and tried only in a copy (runs/referee/pad-offset/tree/).
  It would come with eval/tests/test_pad_offset.py (5 tests, in the copy) and test c below as a canary.

  Against pcbnew 9.0.8, all 21 pads, both outer copper layers (cmp_pcbnew.json):
  - copper centre against ShapePos: largest distance 0.000000 mm (released model: 2.5 mm).
  - 156,282 grid points around the pads, KiCad's own copper polygon against contains(): 32 differ, each within
    .0027 mm of the polygon's edge; with the released model 15,818 differ.
  - the 816 pads without an offset on the same 3 boards: centre = hole, exactly.
  - not in any suite pad, so set in memory on one pad per board (nothing saved): offsets with a y part at angles
    0, 45, 90, 135, 180, 270; 21 settings, largest distance .000001 mm. No offset pad is on a back-side footprint: not tested.

  Tests (reach.md; every board scored by the released scorer and by the copy, no routing):
  a. runs/lead/pwr-r3/b.kicad_pcb: false flags 2 -> 0; T2 .975610 -> 1.0, T3 2 -> 0, deleted 2 -> 0, clean.  PASS
  b. 10 stored dev-v2 boards without an offset pad (from v21's three e6 runs, picked by a rule written first):
     the same tier vector from both, equal to the stored row, on all 10.  PASS
  c. canary: that board plus a GND track ending inside U1.2's real copper (+8V), 1.3 mm outside the hole-centred box:
     the copy's check names it with pad U1.2. The released check does not; there only KiCad's report catches it
     (clearance 2, track_dangling 1; no short, T1 0 with both).  PASS
  Also in the copy: 44 tests pass (the 5 new, test_geom, test_own_checks_e4, test_metrics, test_canaries); the rest
  of eval/tests was not run there.

  Reach (stored boards scored again; 25 pairs, all scored):
  | stored row | released scorer | with the patch |
  |---|---|---|
  | prog-cc in fr-keepout@v21-e6-aa1, -aa2, -aa3 (each) | T2 .984848, T3 2, deleted 14, not clean | T2 1.0, T3 0, deleted 0, clean |
  | badge2016 in the same 3 runs | | no key moves |
  | PWRmeter in the 7 p1 row files with a routed board (placement-v4 x3, grid x3, joint-search-v2) | | no key moves |
  | the 10 guard boards | | no key moves |
  Published numbers: v21's dev-v2 mean T2 over the three runs .950961 -> .951232 (+.000271); clean per run 15, 17, 17
  -> 16, 18, 18; v21's level on prog-cc .984848 -> 1.0. The dev-v2 floor stays .005145 (prog-cc's three T2 agree
  before and after, so its spread stays 0: by the noise file's formula, not recomputed). No p1 number moves. The e5
  rows with the flag (prog-cc in v20-e5, v20-e5-rr, v21-e5, v21-e5-rr) were not scored again.
  A limit of scoring stored boards again: the router imports eval.geom and eval.metrics from the tree it runs in
  (router/fr_keepout/keepout.py, legalize.py, fallback.py; router/search/loop.py:47 calls metrics.own_checks). Under
  a new release v21 itself may route the 2 dev-v2 offset boards differently. Which of those calls reach the pad box: not read.

  OPTIONS
  A. A new release now. 3 referee steps: (1) the release commit (patch, test file, canary, PROTOCOL and RELEASES
     lines); you commit VERSION as before and give the name (I assume e7, with p1 beside it). (2) the stored boards of
     v21's A/A runs and of the place-v1 runs scored again without routing, E0 kept; plus fresh A/A runs of prog-cc
     and badge2016 only (6 board runs, about 30 min), because of the limit above. (3) bars and floors recomputed and
     published under the new name. This stands in for the 3 full A/A runs my brief asks for after an evaluator
     change; say so if you want those (the e6 job again). Numbers that change: the table, and what the 6 runs show.
     e6 and p1 rows are not edited. The pinned inner router's tree (router f5d8428, eval cce1b7c) stays as it is.
  B. e6 and p1 stay. 0 steps; every report with prog-cc, badge2016 or PWRmeter carries one known-defect line naming
     pcb-t83. No number changes. Stays wrong: prog-cc reads incomplete and not clean for v21 where the board is
     complete, and a search that chooses by the scorer's check keeps turning down legal boards beside such pads.
     How many hidden-test boards have such pads cannot be said (never looked at).
  C. The correction waits for the next release that comes for another reason. 0 steps now and B's line until then;
     about 1 step more inside that release, and the table's numbers change then. The next eval/ edit in sight is
     the placement hidden-test path (below), which is not built.
  Why A: the error deletes copper that KiCad accepts; the correction agrees with pcbnew on every offset pad the
  suites have; it moves 3 rows and no floor; the search line reads this check when it chooses a board.
  v21's e6 bar (pcb-npg step 3) does not wait for the answer: it is published from the released e6 rows with one
  line naming pcb-t83. Under A it is published again under the new name.

  The placement hidden-test path (pcb-82go), in 3 lines; not built here, no holdout board looked for or read:
  1. An eval/ script beside eval/holdout.py: inside tools/holdout's sandbox it converts each holdout board with the
     frozen conversion (eval/place_v1_make_input.py) and applies place-v1's filters (about 40 boards, fixed seeded order).
  2. It runs candidate and reference as whole pipelines (placer, then the pinned inner router), P0 first (a P0 failure
     is T2 = 0 and a T0 failure), writes only in $PCB_HOLDOUT_OUT, prints the verdict line; checked with tools/holdout plumbing.
  3. It is an eval/ edit, so a release in any case; it moves no stored row, so it can ride in the same release as A at
     no extra scoring if it is built by then. I would not hold the correction for it.

expected effect: tiers as in the table; tokens: A 3 referee steps, B and C none now; risk under A is bounded: 54 of 56
  dev-v2, all 97 dev-v1 and 33 of 34 place-v1 boards have no offset pad and take the unchanged path (test b).
verify: under A, eval tests and canaries pass in the main tree, the new canary is flagged, and scoring the stored
  boards again gives the table's rows (uv run python runs/referee/pad-offset/reach.py does it for the copy, 85 s).
rollback: revert the release commit and its RELEASES line. e6 and p1 rows are never edited, so they stay valid.

lead note (REVIEW c20261011-023326; facts beside the letters; no option and no default is changed by me):
  1. Checked by me: the patch applies to HEAD (git apply --check), eval/geom.py only, 16 added / 2 removed; nothing
     under eval/, scoreboard/, router/ or tools/ changed in this cycle (git diff --stat 1a084cd c8799d8); reach.json's
     moved list is prog-cc in aa1, aa2, aa3 plus tests a and c; +.000271 = .015152 / 56. The router's imports of
     eval are as the request says, and wider (reroute.py, stub.py, stitch.py import metrics too).
     Not run again by me: cmp_pcbnew, the 44 tests, reach.py.
  2. Which pad model the frozen router reads under A depends on the suite (my read of the code, not a run):
     - dev-v2 and dev-v1 (eval/jobs/aa_runs.py:118-124 and 190): the worktree is the release commit and only router/
       is restored to the candidate's commit. v21 (f5d8428) then imports the NEW eval/geom.py in keepout.py,
       legalize.py and fallback.py. A release that edits geom.py changes what the frozen router does beside offset
       pads; the 6 fresh board runs of A are what measures it.
     - place-v1 (eval/e2e.py:116-131, eval/place_suite.py:272): the pin is a tree with router/ at f5d8428 and eval/
       at cce1b7c. Its own legalizing keeps the OLD model while the scorer has the new one, unless the pin's eval
       commit moves too (a new pin: the p1 rows are then a new series). Cost of the old model seen there: none in the
       one stored run I read (PWRmeter under placement-v4: the pin deleted 0, T2 1, T3 0).
     So under A as written, one router commit runs with two pad models, one per suite. The request says the pin's
     tree stays; it does not name this.
  3. What each letter costs the plan:
     A. 3 referee steps and your VERSION commit with the name. v21's bar is published twice (e6 now, the new name
        after). If you want the 3 full A/A runs instead of the 6 board runs: 3 pairs of dev-v2 + dev-v1 runs, about
        100 min a pair by my notes of the e6 job (not read again).
     B. No step. prog-cc stays T2 .984848 and not clean in v21's bar for a reason that is the scorer's: in mean T2
        that is .00027, far under the +.01 rule and the floor .005145; but a candidate whose track happens not to
        end in the false box reads as one board newly clean, and the gain rules that count clean boards see that.
     C. As B until the next release. Two changes that would each need a release or a new pin are in sight and
        neither is decided: the placement hidden-test path (pcb-82go, not built) and, new in this cycle, the frozen
        router's handoff to Freerouting (pcb-2zca, builder, informational: on 1-Wire-Wing and cat-trainer the
        clearance in the DSN is below the board's solder mask margin, and the copper deleted there is mask bridges
        of a track against a pad). If the PLAN orders that fix, one new pin and one new series cost less than two.
decision: accepted by the human on 2026-10-11
