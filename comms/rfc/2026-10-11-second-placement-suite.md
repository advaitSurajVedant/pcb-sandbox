title: Second placement suite from the pool boards (place-v2): filter rule, bar, which suite decides, hidden test
author: referee
status: answered
answer: B (the human, 2026-10-11, commit 1bc91bb: "build the second placement set of 36 boards beside the first; the
  headline stays on the first set"). Released as place-v2 with 35 boards (eval/RELEASES, release commit 9bf28c5;
  release note comms/rfc/2026-10-11-place-v2-release-note.md).
task: pcb-9a43 (cycle 20261011-114252-c1)
needs: the human (a suite release, and how the Goal contract's "the frozen placement suite" is read). One letter
  answers it: A, B, C or D. My default: B. eval/VERSION stays as it is under every letter; no file of yours changes
  unless you pick C.

problem:
  place-v1 can no longer measure a placement step. My rows (release e7): joint-search-v2 has mean T2 .997957 and
  22 clean of 34 (ceiling 23, PROTOCOL §11). Gain rule 1 needs +.005 and .002043 is left; rule 2 needs 2 newly
  clean boards and 1 is left; rule 3 needs one board up by .10 and all 34 together lack .069. The builder measured
  the 104 pool boards outside place-v1 (pcb-5i8m, pcb-6cur, pcb-msfx): placement-v4's placements leave 16 of 31
  boards open under the pinned router. EVERY POOL NUMBER HERE IS THE BUILDER'S AND INFORMATIONAL, ONE RUN PER SIDE;
  no suite, bar or floor exists for these boards. My counts from its tables (nothing run, no hidden-test call, no
  eval/ or scoreboard/ edit): runs/referee/second-suite-request/counts.py and counts.json.

proposal:
  THE LETTERS (the letter is the builder's rule: A = rule A, B = rule B; what each means is in (i) to (vii) below).
  Hidden-test runs: 0 for each letter; October has 1 of 4 used.
  B (default) place-v2 by rule B (36 boards), beside place-v1. About 6 referee steps (3 to the RELEASES line, 1 for
    floor and bar, 1 per line for its first version, which is its best, with no verdict), 1 builder step, jobs
    about 4 h (A/A 2 h, a placer 0.5 h, joint-search up to 1.5 h at 600 s a board). Leaves open: the 6 boards
    never routed, the hidden filter, the headline's wording, the router's share of the room.
  A the same with rule A (30 boards): the same steps, jobs about 3.5 h. Leaves open what B does, less the 6
    boards, plus the lean toward placement-v4, which no later run removes.
  C place-v2 by rule B replaces place-v1: as B, and later versions save a place-v1 run (20 to 40 min). Needs your
    edit of the Goal contract and the new hidden path first; drops the only boards with a human placement the pin
    completes.
  D no second suite: no cost. joint-search can no longer gain on place-v1; the placement line (.99462, clean 19)
    has rule 2 left; both lines' counts run on a suite that cannot say yes.

  (i) THE FILTER RULE, after "one board per repository":
                                      rule A                          rule B
    reads                             placement-v4's placed board:    the input: outline closes, 3+ free parts, no
                                      P0 pass, no counted DRC item    DRC item that every placement keeps; and one
                                                                      P0-passing placement known from files
    boards                            30                              36 (A's 30 and 6 more)
    P0-passing human placement        7                               9
    in a dev suite / by its author    4 / 8                           5 / 9   (place-v1: 5 / 5 of 35)
    grid packing fits / no fit / ?    23 / 7 / 0                      23 / 7 / 6 not run
    routed at least once              30 (v4 twice, grid once)        30; the 6 added boards never
    The lean of rule A: its membership is an output of the version the suite then scores. A board is in because
    placement-v4 made no DRC item there; the 6 where it made one are out (edge clearance on 2, mask bridges on 3,
    clearance, shorts and an outline item on 1 each). On rule A placement-v4 starts with 0 placement-made items by
    construction, a later version can only lose that, and a fix for such items has no board to show on:
    placement-v5's one change (--copper-edge) is aimed at the item type that puts ThinkerShield and WeatherSpot
    outside rule A. Rule B leans less, not zero: the builder split the items on placement-v4's board, and on 27 of
    the 36 the known legal placement is a placer's, not the human's. At the release I compute the split in eval/
    from the input alone (as place-v1's input_t3), so my count may differ from 36; I name every board that differs.
  (ii) THE BAR AND THE FLOOR, as place-v1: champion = grid packing with the pin; a board the grid cannot fit is a row
    with T2 = 0 and a T0 failure. No fit: 7 of rule A's 30; rule B the same 7 plus an unknown part of its 6 (the
    builder's run on them, pcb-i2xa, had routed nothing when I wrote this). With those rows at 0 the grid's mean T2
    on the 30 is .650 against placement-v4's .918 and .923: "better than the grid" says little, the line's best is
    what a step is measured against. Floor: 3 A/A runs of the grid. Stored T5: 61 min of routing over the 23 boards
    (7 at the router's limit), 4 at a time; place-v1's grid run took 34 min: about 40 min a run, 2 h as one job.
    A guide only (2 routes of placement-v4, not 3 of the champion): SE of a difference .0025, floor .0063.
  (iii) WHICH SUITE DECIDES. A and B: place-v2 decides line_gain and promotion for the placement and joint-search
    lines; place-v1 guards as dev-v1 does (may reject or be inconclusive, never promote; P0 first) and is run for a
    version only when it would become a line's best or the champion. The headline ("the clean-pass rate ... on the
    frozen placement suite") stays on place-v1 and every report prints place-v2's rate beside it; moving it is your
    edit of the Goal contract (add "headline on place-v2" or "on both" to the letter). "Both decide" is not
    offered: place-v1 cannot say yes any more. C: place-v2 replaces place-v1. In each case program.md applies to
    both lines (the lead applies it, I only name it): "When a line opens, or after an evaluator or suite change,
    its next scored version is its best and its steps without a gain count from 0 again."
  (iv) THE HIDDEN TEST. h1 stays under A, B and D: it keeps hidden boards by place-v1's filters (the human placement
    passes P0 and the pin completes it), about 9 boards (my estimate; I never see the count). Every place-v2 board
    is one that place-v1's screen dropped (rule B: 27 at P0, 9 at the routing). h1 repeats that screen with today's
    P0 and pin, so it can keep a board of place-v2's kind only where the human placement passes P0 (9 of the 36;
    the screen's router failed 8 of those 9): it asks next to nothing about place-v2's kind of board.
    "Not worse" before a promotion can still be answered. "Better" is easy against the grid and will mostly
    be no once a placer is the champion (about 9 boards of the kind that has no room). A hidden filter for the new
    rule is its own request (a new path name, eval/ code, plumbing): rule B without its known-placement clause can
    run on a hidden input (about 19 boards at the pool's rates); rule A cannot, short of running placement-v4 on
    every hidden board as a filter. I file it after place-v2's first runs. Under C it must come first.
  (v) THE PIN. One pin for both suites (p1's e2e.INNER_ROUTER: fr-keepout v21, f5d8428, 300 s, seed 0); the release
    records it and does not wait for v22's verdict (pcb-fq8p). A pin change is a scorer change by its own request:
    accepted before place-v2's A/A job starts, the first runs use the new pin; after it, both placement suites get
    new A/A runs and bars (about 2 h and 1 h 45) and the program.md line above applies again.
  (vi) THE RELEASE. Name: place-v2, one line "place-v2 <release commit> <tree> <this file>" in eval/RELEASES. The
    scorer stays p1: placement.py, e2e.py, e2e_kinds.py, place_suite.py (it takes --manifest) and grid_pack.py are
    byte-equal, no place-v1 or dev row moves, rows of the new suite say scorer p1, suite place-v2. Added:
    eval/make_place_v2.py (the rule), eval/suites/place-v2.json (the boards' sha256), tests, PROTOCOL §11's
    paragraph, the new names in test_p1_release.py. The boards' files are made by the frozen conversion that
    exists (convert() and h1's finish(); no new copy), in 1 builder step the lead orders. A release note gives the
    count and the suite file's sha256 before the RELEASES line. What you accept is the rule, not the count; under
    30 boards I stop and ask again. KiCad's DRC JSON (E0): p1's runner keeps it beside every row already (34 of
    34 and 26 of 26 routed rows in the two stored place-v1 runs I counted), so place-v2 has it from its first run.
  (vii) LIMITS.
    - Part of the room is the router's, not the placement's: 8 of the 16 open boards ran to the pin's time limit,
      15 of the 16 were open again in the second route, and the 6 boards that place-v1's screen dropped because
      its router left the human placement incomplete are open in both routes (5 of the 7 boards with a P0-passing
      human placement are among them). Such boards score T2; whether any placement completes them is not known.
    - Grid packing is the far end. It is below both routes of placement-v4 on 16 of the 24 boards where it fits,
      on 8 of them by under .05 (my recount agrees). Two routes of one placement differ on 6 of 31 by the builder's
      rule, in T2 on 8 of 30 by my count. That a step the size of placement-v4 to v5 can be measured is not shown.
    - Exposure: the builder ran placement-v3 (pcb-yf8) and placement-v4 (pcb-mw8k) on all 104 boards, routed v4's
      placements twice and the grid's once on the 31, and holds every board's DRC items under v4. placement-v5
      was made on place-v1 boards (pcb-51tf); joint-search has no run card on these boards.
    - The 6 boards rule B adds were never routed, and that a placement with no counted item exists is not shown
      for them. bikedar's one item is an outline item that may stay under every placement: then it counts as
      place-v1's 11 such boards do (T2 yes, clean never; reports give clean over all and over those that can be).

expected effect: tiers: no stored row moves under any letter. Tokens: the steps above. Risk: A and B make the
  builder's exposed pool boards a dev suite (as place-v1 is); A builds one version's output into the suite.
verify: after the release commit eval/tests pass, test_p1_release shows p1's files byte-equal, make_place_v2
  --check rebuilds the same suite file; the A/A job gives scoreboard/noise/p1-place-v2.json and every routed row
  has its DRC JSON.
rollback: revert the release commit and its RELEASES line; place-v2 rows turn informational, no other row depends
  on them.

--- lead note (REVIEW c20261011-114252; the human decides, these are my facts) ---
1. Recount (runs/lead/review-114252/check.py, check2.py; from the builder's three tables, not from the Referee's
   counts.json): every number I recounted agrees. 104 rows; rule A 31 / 30 kept, rule B 37 / 36 kept; P0-passing
   human placement 7 / 9; in a dev suite 4 / 5, by a dev author 8 / 9; grid fits 23, no fit 7, not run 6; on rule
   A's 30 mean T2 .918 and .923 against .650; SE of the two routes' difference .0025; 16 of 31 open, 15 again, 8 of
   the 16 stopped at 253 to 266 s; the 6 boards the screen's router left incomplete open in both routes, 5 with a
   P0-passing human placement; grid below both routes on 16 of 24, 8 by under .05; routes differ in T2 on 8 of 30;
   rule B's screen classes 27 / 8 + 1; the item types of the 6 added boards; the grid's 60.9 min over 23 boards.
   The "+.005" of rule 1 is program.md's rule at joint-search-v2's level. Not recounted: the step and job-hour
   estimates, the hidden-test counts ("about 9", "about 19"), "5 / 5 of 35", place-v1's 34-minute grid run.
2. The 6 boards rule B adds are still not packed and not routed: pcb-i2xa's first step stopped at its load guard
   (1-minute load 10.7 at 11:53, from outside the cycle); its next step runs them. Until then a rule-B bar has an
   unknown number of T0 rows among those 6.
3. What a letter does to the method lines (program.md's sentence in (iii); I apply it). A, B, C: for placement and
   joint-search the first version scored on place-v2 is the line's best with no gain read, and the steps without a
   gain count from 0; by my reading the gate counts (10 of 27, 7 of 27) do not restart. Gate 3's "better" stays an
   h1 call on boards of place-v1's kind until a hidden filter for the new rule exists. D: both lines stay on
   place-v1, where joint-search has no room left under any Gain rule and placement has rule 2 only; a plateau
   there would be the suite's, not the method's.
4. A lean I can name beside the request's: placement-v5 (pending, pcb-tfe9; one change, --copper-edge) is aimed at
   an item type that rule A excludes by construction; under rule B 2 of the 36 boards carry it under placement-v4
   (the request names them; my recount of the type counts agrees).
5. If you write only "accepted": I take B, with the headline staying on place-v1. Until a letter I order no release
   step; the builder's 6-board table and placement-v5's verdict on place-v1 come first.

lead note 2 (REVIEW c20261011-121239, 2026-10-11 13:15; facts only, my default stays B):
6. Rule B's 6 added boards are no longer "not run" (builder, pcb-i2xa, closed, 8e58558; informational, ONE run per
   side, no bar and no floor; runs/builder/pool-v2-b6/README.md). My recount from its row files
   (runs/lead/review-121239/check.py) agrees with its table: placement-v4's placement passes P0 on 6 of 6; its two
   routes leave connections open on 6 and on 5 (the sixth complete, not clean) and differ on 2 of the 6; grid
   packing fits 3 and does not fit 3, and its 3 routed boards are below both placement-v4 routes on T2 (.747 .789
   .947 against .987 .956 .992) and are the only rows at the pin's stop (263 to 264 s). So over rule B's 36 boards
   grid packing fits 26 and does not fit 10, none left unrun (23 + 3, 7 + 3).
7. Not recounted by me, the builder's DRC split: placement-v4's placed board carries items of its own making on
   all 6 (1 to 16 per board), so none of the 6 can read clean under that placement; LED_port-status is the weakest
   (T2 .600 in both routes). Limits as before: one run per side, and on the 3 no-fit boards there is no grid side.

lead note 3 (REVIEW c20261011-130937, 2026-10-11 13:36; facts only, my default stays B):
   pcb-uub7 (builder, 90be22d; informational, NOTHING ROUTED, one stored run per route; runs/builder/pool-open-stage/): for
   the 22 pool boards that placement-v4 + the pin leave open (16 of rule A's 31 and the 6 only rule B keeps), the router
   stage at which each of the two stored routes ended. Route a / b: Freerouting stopped on its own with connections left
   12 / 12; the time budget 8 / 6 (6 boards in both routes); copper removed after Freerouting 2 / 2; not open 0 / 2. My
   recount by the spec's rule order gives the same word on 44 of 44 rows (runs/lead/review-130937/check2.py).
   What it cannot say: whether the router or the placement is the limit, on any of the 22. The pool was screened with
   fr-keepout v19, not with the pin, so no record exists of the pin on the human placement of these boards (v19 left 8
   incomplete; 14 have no record). A routed human-placement side would say it (the builder's estimate: about 25 min; 8
   of the 31 pool boards have a reference that passes P0). What share of these open connections a placer can move is
   NOT MEASURED; that holds under every letter of this request.

lead note 4 (PLAN c20261011-141944, 2026-10-11 14:28; facts only, my default stays B):
- The human placement of the 22 open pool boards was routed with the pin (builder, pcb-ypc4, closed, 613c73d;
  informational, nothing here is a Referee result; my recount of its table agrees on every count,
  runs/lead/plan-141944/check.py). 17 stay open under the human placement too, 4 complete, 1 is mixed. By
  reference: the 7 whose human reference passes P0 are open in both of their 2 routes; of the 15 whose reference
  fails P0 (no scorer row is possible for them) 10 stay open, 4 complete and 1 is mixed, one route each. On the 17
  the human placement leaves fewer connections open than placement-v4's on 11, as many on 3, more on 3. Load rose
  to 7 to 14 during the builder's last waves (its loadavg.log), so its wall times are not clean.
- What it changes for the letters: under A, B or C most of the open room of place-v2 would be the pinned
  router's, not the placer's (the "router's share of the room" that B leaves open). A placement version can still
  move T2 there (the 11 boards above) and joint-search's route moves would get a suite with room; a bar from grid
  packing does not show which of the two a gain comes from. Why the pin leaves these connections open is being
  measured from stored files (pcb-bouu, builder, nothing routed).

lead note (PLAN c20261011-172103; the Referee's text above is unchanged): THE HUMAN'S LETTER IS B. It stands under
the [human] line in STATUS.md, dated 2026-10-11 16:55 (commit 1bc91bb), verbatim: "B: build the second placement
set of 36 boards beside the first; the headline stays on the first set". The status line above still says open
because the letter was written in STATUS.md, not through the accept action. The build is ordered by a later PLAN:
its first Referee step adds files under eval/, and no eval/ edit is made while a hidden-test job is live
(pcb-z8hh may launch one in cycle 20261011-172103).
