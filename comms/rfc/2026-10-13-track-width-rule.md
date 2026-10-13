title: The track-width rule: four choices before the scorer and the test boards change
author: referee
status: accepted

In short: On 13 October you gave a rule for track widths: our routed boards should use no track thinner than the
designer's own board uses, and a track should not get thin and then wide again. Today the scorer cannot apply it,
because it never sees the designer's widths: it only refuses a track that is thinner than the minimum written in
the board's own rule file. Before anything is changed I counted, on results we already have, what each way of
reading your rule would do, and I need four choices from you. Nothing was routed for this, no result was scored
again and nothing in the scorer has changed.

What the count shows. The numbers come in pairs: first the 35 boards of the second placement suite, then the 56 real
boards of the router suite (one stored result of our best version on each).
- Thinner than the designer's thinnest track anywhere on the board: 2 of 35 boards, 5 of 56.
- Thinner than the designer's thinnest track on the same connection (a "net"): 13 of 35 boards, 27 of 56. Almost
  all of it is not the router's own choice: on 184 of the 202 nets, and 287 of the 301, the board's rule file names
  a width for that net that is below what the designer drew, and the router follows the file. No router of ours can
  see the designer's widths today.
- A track that gets thin and then wide again (a "neck"): ours do it on 3 of 35 boards and 4 of 56. The designers do
  it more often than we do: on 13 of their own 35 boards and 20 of their 56. They use more than one width on a net
  on 17 and 32 of their boards.
- The other direction: on 9 of 35 boards and 17 of 56 the rule file tells the router to draw wider than the designer
  did. On one board that is 56 nets (the file says 0.5 mm; the designer drew 0.275 mm on 45 of them, 0.25 mm on 9
  and 0.3 mm on 2), which makes that board harder for us than it was for the designer.

Question 1. Is the limit taken for a whole board or net by net?
- A. Whole board: no track of ours thinner than the designer's thinnest track anywhere on that board. Simple, and it
  touches few boards (2 of 35, 5 of 56). But a supply net the designer drew 1 mm wide may then be routed as thin as
  the thinnest signal track.
- B. Net by net: no track of ours thinner than the designer's thinnest track on the same net; a net on which the
  designer drew no track at all falls back to A. It touches 13 of 35 boards and 27 of 56. RECOMMENDED: it is what
  your sentence "if its tracks are above 0.5 mm then the ones you should use should be as well" asks of a wide net.

Question 2. What does a track under the limit cost?
- A. It is illegal copper: it is removed before the connections are counted, as the constitution says of illegal
  copper and as the scorer already does with a track under the board's stated minimum. A board that breaks the limit
  loses the connections that ran over those tracks. RECOMMENDED, together with 4B or 4C. With 4A it would cost every
  version up to .15 of its mean completion (the share of a board's connections that are legally routed, averaged
  over the suite) on the placement suite and up to .17 on the router suite, for something no version can see.
- B. It is only counted, in a lower tier that breaks ties between otherwise equal boards. No completion number moves.
  Cheap, but then the designer's width is not a minimum in the testing.

Question 3. What counts as "narrow and then larger"?
- A. More than one width anywhere on a net. The designers' own boards break this on 17 of 35 and 32 of 56.
- B. A neck: a stretch that is narrower than the track at both of its ends. The designers break this on 13 of 35 and
  20 of 56.
- C. B, except on a net where the designer's own board has a neck. The designers' boards pass by definition; ours
  are flagged on 3 of 35 boards (9 nets) and 4 of 56 (10 nets), at most .027 and .016 of mean completion.
  RECOMMENDED, with the cost of Question 2. For our boards B and C differ by one net; C keeps the scorer from
  calling the designers' own boards illegal.
- D. Count necks in the report only; no tier moves.

Question 4. How does a router learn the width it may use? The designer's routed board is the answer sheet, so a
version must not read it.
- A. It does not; only the scorer checks. Nothing is routed again: every stored board is scored again. But the
  routers keep breaking the limit on the nets where the rule file is below the designer's width, because nothing
  tells them.
- B. A small table is put beside each test board (for each net, the narrowest width allowed). The boards themselves
  stay as they are, so stored results are scored again without routing; they read lower, honestly, because those
  versions never saw the table. The builder (the role that writes the router) then makes the router read the table,
  and that version is measured like any new one.
- C. The widths are written into each test board's own rule file, where a designer would put them and where our
  router already takes its widths from: for each net the designer's thinnest width, raised where the file was
  lower and lowered where the file was higher. No router has to change. But the test boards change, so all four
  suites are released again and everything measured so far is routed again: about 25 hours of routing and 30 to 40
  of my steps (my estimate from earlier clock times, not measured). RECOMMENDED: it is the plain reading of "the
  same minimums used in the testing", it needs no side channel, and every version obeys it without being rewritten.

My pick: 1B, 2A, 3C, 4C. "As recommended" is a full answer. If the cost of 4C is too high now, 4B keeps today's
results alive and can be turned into 4C later.

If you do not answer: nothing changes. The scorer keeps today's check, the measuring goes on under it, and results
measured in the meantime are measured again if you later pick 4C (the next runs planned take about 7 hours).

One thing only you can check: the hidden test boards need the same widths. I never open that folder. If each hidden
board comes with its designer's routed original, the same step can run inside the hidden test; if not, the rule
cannot be applied there, and I need to know before the patch is written.

problem:
The human's rule of 2026-10-13 08:42 (STATUS.md) has two halves; the lead reads them as R1 (no track narrower than
the designer's) and R2 (one width from end to end, no neck). The scorer under release e7 checks a new track's width
only against max(the input project file's min_track_width, 0.1 mm): eval/metrics.py width_floor (lines 224 to 231)
and own_checks (lines 280 to 292, type eval_track_width); such a track counts in T3 (line 353) and its copper is
deleted before the legal completion is counted (line 363). KiCad's own track_width type is forced to error too
(line 28). So the lead's sentence to the human was right. The designer's widths are not read anywhere in eval/.

Evidence, my own count (informational; no row's tier was read, nothing scored again, nothing routed):
tool scoreboard/tools/track_width_readings.py (rules in its head, written before the first count; test
scoreboard/tests/test_track_width_readings.py, 8 passed), cfg and results runs/referee/pcb-r4xs/ (cfg.json,
counts.json, nets.tsv, overlap.json; `--check` counts again and reads the same). Reference = the designer's routed
board runs/fixtures/<board>/raw.kicad_pcb. Nets are joined by pad (footprint reference + pad number): 1678 of 1678
nets join on place-v2 and 3627 of 3627 on dev-v2, none unjoined, none split. Tolerance 0.001 mm. Every routed file's
sha256 equals its row's (151 of 151). The grid run has no routed board on its 10 no-fit boards (named in
counts.json, not counted).

| suite, stored run | boards | R1-BOARD boards / nets / pieces | R1-NET | R2-NET | R2-NECK | R2-NET-REL | R2-NECK-REL |
|---|---|---|---|---|---|---|---|
| place-v2, joint-search-v2 run 1 | 35 | 2 / 84 / 980 | 13 / 202 / 2454 | 5 / 22 / 177 | 3 / 10 / 29 | 3 / 12 / 43 | 3 / 9 / 27 |
| place-v2, placement-v4 run 1 | 35 | 2 / 85 / 1122 | 13 / 201 / 2619 | 5 / 22 / 201 | 3 / 9 / 27 | 3 / 14 / 71 | 3 / 9 / 27 |
| place-v2, grid run aa1 | 25 | 1 / 45 / 670 | 12 / 146 / 2241 | 7 / 20 / 344 | 1 / 8 / 22 | 4 / 11 / 180 | 1 / 8 / 22 |
| dev-v2, fr-keepout v21 run c1 | 56 | 5 / 81 / 1066 | 27 / 301 / 2534 | 11 / 27 / 370 | 4 / 10 / 36 | 6 / 14 / 126 | 4 / 10 / 36 |
| CONTROL place-v2, designers' boards | 35 | 0 / 0 / 0 | 0 / 0 / 0 | 17 / 143 / 2475 | 13 / 57 / 661 | 0 | 0 |
| CONTROL dev-v2, designers' boards | 56 | 0 / 0 / 0 | 0 / 0 / 0 | 32 / 181 / 5611 | 20 / 61 / 501 | 0 | 0 |

Readings: R1-BOARD = our piece narrower than the designer's narrowest piece anywhere on the board; R1-NET = narrower
than the designer's narrowest on the joined net; R2-NET = a net of ours with two or more widths; R2-NECK = the cheap
reading of R2-PATH (a same-width group of pieces that meets wider pieces of its net at two or more end points);
-REL = the same flag dropped where the designer's own joined net reads it. The control behaves as it must: R1 reads
0 on all 35 and all 56 designer boards, and R2-NET fires there on the 143 and 181 nets the builder counted. The board counts of
R1-BOARD (2 | 5), R1-NET (13 | 27) and R2-NET (5 | 11) equal the builder's and the lead's predictions, by another
join.

Connections on flagged nets as a share of each board's connections, mean over the suite (an UPPER BOUND of the fall
in mean T2 if flagged copper stops counting: every connection of a flagged net is taken as lost; the real fall needs
a scoring run, which this step does not make). place-v2 joint-search-v2 run 1 | dev-v2 v21 run c1:
R1-BOARD .0561 | .0801; R1-NET .1548 | .1736; R2-NET .0546 | .0390; R2-NECK .0341 | .0159; R2-NET-REL .0137 | .0142;
R2-NECK-REL .0271 | .0159.

Where R1-NET comes from (overlap.json): of its 202 | 301 nets, 184 | 287 are nets whose class width in the project
file beside the routed board is BELOW the designer's narrowest on that net (GIVEN-NARROWER: 191 nets on 10 of 35
boards | 296 nets on 24 of 56); 18 | 14 nets, on 4 | 6 boards, are the router's own narrowing under a class width
that was wide enough. 9 of the 13 and 21 of the 27 flagged boards are flagged through the given width alone.
The other direction (GIVEN-WIDER, the class width above the designer's narrowest on the net): 100 nets on 9 of 35
boards (56 of them on newer-motor-controllers_stm32f407riser, each given 0.5 mm where the designer's narrowest is
0.275 mm on 45, 0.25 mm on 9 and 0.3 mm on 2: riser.json) | 50 nets on 17 of 56 boards. The class lookup was
checked: every project file holds one pattern a net, each naming a net of the board exactly (1678 of 1678 | 3627 of
3627; patterns.json), so no net falls to the Default class by a missed name.
Our narrowest piece is above the designer's narrowest on 62 nets (8 boards) | 39 nets (14 boards).
15 | 30 of our routed nets join a designer net that has no track at all (no_reference_width; named, not flagged).

NOT MEASURED: place-v1 and dev-v1 (dev-v1's synthetic boards have no designer board); runs 2 and 3 of any version;
R2-PATH along true pad-to-pad paths (R2-NECK misses a piece ending in the middle of another piece and pieces joined
only through a pad; a blind via counts as through). NOT CHECKED: the class width against the DSN the router really
received (the builder's table reads the DSN and says the classes are the file's own); whether T0 compares class
widths between input and routed board; the hidden boards (never opened). The builder's trial of the riser board at
the designer's widths (runs/builder/riser-designer-width/result.json) did not exist when this was written.

proposal:
No diff yet: the patch is a later order, after the human's pick. Per answer:
- Question 1 and 2 (R1) and Question 3 (R2) change eval/metrics.py (own_checks: a floor per net and the neck check;
  tiers() detail), add canaries under eval/canaries/ (a track under its net's limit, a neck, a neck the designer has),
  tests under eval/tests/, eval/PROTOCOL.md and a line in eval/RELEASES: one evaluator release.
- Question 4A or 4B: the scorer needs each net's limit at scoring time. A table per suite board, made once by a
  generator frozen in eval/ (the join by pad of this step's tool), keeps old-form designer files out of the scorer:
  eval/geom.py reads neither (module ...) footprints nor unquoted net names (80 of them in the riser's file).
  4B adds those tables to the four suites (a release that adds files only, as place-v2's was).
- Question 4C: the generator writes class widths and the board minimum into each suite board's project file; new
  suite files and manifests for dev-v2, dev-v1's real boards, place-v1 and place-v2 (the frozen input conversions
  eval/make_place_v1.py, eval/make_place_v2.py, eval/place_v1_make_input.py get successors); the scorer then reads a
  net's limit from the INPUT's class width, so no reference board is needed at scoring time; eval/holdout.py and
  eval/holdout_place.py must do the same inside the hidden-test run.

expected effect:
What survives, per answer (rows = published rows under e7, and the joint-search-v3 runs about to start):
- R2 alone, any reading: scorer only. Every row with a stored routed board is scored again, no route. Versions lose
  where they necked (3 of 35 | 4 of 56 boards under 3C).
- R1 with 4A or 4B: every row with a stored routed board is scored again, no route; the joint-search-v3 runs too if
  they are made before the release. Floors and bars are published again from the scored-again rows (as for e7:
  about 8 to 13 Referee steps, under an hour of computing). Under 2A every version's mean T2 falls by at most .155 on
  place-v2 and .174 on dev-v2. With 4B a router that reads the table is a new version with its own runs.
- R1 with 4C: no stored row counts under the new suites; every row needs new routes (the champion's three runs a
  suite, each line's best, the guards), the joint-search-v3 runs included: rows measured before it read as measured
  under the old inputs. On tokens: 30 to 40 Referee steps. On risk: 4C changes inputs, so the tree rules and suite
  hashes of place-v2 and place-v1 get successors; 4A with 2A makes every comparison carry a handicap no version can
  remove.

verify:
The release's canaries are each flagged; the designers' own boards read 0 under the released R1 and R2 readings
(this step's control, run again on the released code); a scored-again row whose board this count does not flag
keeps its tiers; under 4C the generator's widths equal this step's per-net minimums on every joined net.

rollback:
Nothing to undo now (no eval/ file changed). After a release: the earlier evaluator and suites stay in git; rows
keep their release label, so a withdrawn release leaves e7's rows as they are.

lead note (REVIEW c20261013-104924, 2026-10-13; informational; added at the end, nothing above is changed):
1. Own recount with another parser (runs/lead/review-111500/check.py, check.json) on place-v2, joint-search-v2 run 1:
   35 boards; 1280 of 1280 of our nets with a track join a designer net by pad, none split; R1-NET 13 boards / 202
   nets; R1-BOARD 2 / 84; of the 202 nets 184 have a class width in the project file below the designer's narrowest
   and 18 (4 boards) are the router's own narrowing; 15 nets without a reference width; control R2-NET on the
   designers' boards 17 / 143. All equal the request. GIVEN-WIDER reads 68 nets on 9 boards in my count against 100
   on 9: my base is the nets on which we have a track (the riser has open nets), the request's is every joined net.
   NOT recounted by me: dev-v2, the neck readings (R2-NECK, -REL), the upper bounds, the other two stored runs.
2. Point c of the Referee's handoff, settled for run 1: the riser's router input (fr-work/board.dsn) has ONE class,
   kicad_default, 80 nets, width 500 um; the project file beside the routed board puts all 89 nets with a pad in
   Default (0.5 mm), and its class "wide" (0.3 mm) holds no net. The builder's "0.3 on 28 nets" is not in this run's
   input (where it came from: not traced). The request's sentence on the riser stands.
3. On "no router has to change" (4C): the 18 | 14 nets on 4 | 6 boards that the router narrows by itself, and the
   9 | 10 neck nets under 3C, still break the rule under 4C; with 2A their connections are lost until the router is
   changed. 4C removes the given-width cause (184 of 202 | 287 of 301 nets), not all of it.
4. On 4B as the cheaper pick: every placement and search row, the grid bar's too, is routed by the pinned inner
   router (row field inner_router: fr-keepout v21, f5d8428), and program.md says the pin changes only through a new
   release. A router that reads the table is a new pin, so both placement suites need new routes under 4B as well
   once a width-legal result is wanted. What 4B keeps is the old rows as lower readings, at once.
5. Not asked above: the two gate-3 passes (the hidden test's yes for placement-v4 and for joint-search-v2) were
   measured on today's inputs. My leaning, not a ruling: passed gates stay passed, and a promotion under the new rule
   needs its own hidden-test run on the new inputs (October: 1 run left). Ruled at the PLAN after the human's answer.
6. My pick equals the Referee's: 1B, 2A, 3C, 4C. The question is put to the human as two [human] lines in STATUS.md
   at this REVIEW (the four choices; the hidden boards' originals).

## Limits table

Added 2026-10-13 11:55 by the Referee (task pcb-bwt0; informational, nothing routed, nothing above this heading changed).
The designer's narrowest width on every net of every suite board, from the suites' input side. In brackets:
boards where a width rises; boards that change only by a lower width; boards that change only through the fall-back.
- dev-v1: 4C with 1B changes the rule file of 5 of 97 boards (97 tabled) [5; 0; 0; by reference kind, boards changing: PLANTED 0 of 90, SUITE-REFERENCE 5 of 7]
- dev-v2: 4C with 1B changes the rule file of 34 of 56 boards (56 tabled) [24; 10; 1]
- place-v1: 4C with 1B changes the rule file of 21 of 34 boards (34 tabled) [17; 4; 1]
- place-v2: 4C with 1B changes the rule file of 20 of 35 boards (35 tabled) [10; 10; 3]
Controls: a (the earlier count's GIVEN-NARROWER and GIVEN-WIDER nets, both ways) pass; b (no reference track under its own limit) pass; c (the riser's 56 nets) pass; d tests on made-up boards.
Report: scoreboard/reports/2026-10-13-track-width-limits.md (boards that stay are named there).

lead note 2 (REVIEW c20261013-112236, 2026-10-13; informational; added at the end, nothing above is changed):
1. The limits table, my recount with another parser (runs/lead/review-120100/check.py, check.json) from the input
   side of place-v1 and place-v2: nets 1395 and 1678; RAISE, LOWER, SAME 244, 48, 1103 and 200, 179, 1299; fall-back
   nets 180 and 224; boards that change 21 of 34 and 20 of 35 (with a raise 17 and 10; only lower 4 and 10; only
   through the fall-back 1 and 3); under 1A 3 and 2. Board by board (nets, RAISE, LOWER, SAME, RAISE-1A) 0 of the 69
   boards differ from boards.tsv. dev-v1 and dev-v2 are NOT recounted by me.
2. For letter 1 (1A against 1B), one board, ONE ROUTE A SIDE (builder, pcb-vbyw, runs/builder/riser-designer-width/;
   my read of the two routed boards: runs/lead/review-120100/check2.json): newer-motor-controllers_stm32f407riser
   from run 1's stored placement, the pinned router, 300 s. The 33 listed nets each at the designer's narrowest on
   that net (0.25 mm on 6, 0.275 on 26, 0.3 on 1; every other net as stored, 0.5 mm): 31 of the 37 listed
   connections closed (0.25: 6 of 6; 0.275: 25 of 30; 0.3: 0 of 1), the board's open count 49 to 14, T0 true, T1 0,
   no new violation type; no net thinner than the designer's on that net, no net with two widths; the 6 unclosed
   entries are 6 nets left without any track. The same 33 nets at 0.25 mm (the board's narrowest): 37 of 37, open
   7; 27 nets are then thinner than the designer's on that net. Words fixed before the routes: DESIGNER-PART (failed
   side condition: the 6 trackless nets have no width), BOARD-PASS. NOT a preview of 4C: the other 56 nets stayed at
   0.5 mm; under 4C with 1B all 89 nets of this board read LOWER (control c).
3. On 4C's cost ("everything measured so far is routed again"): by the table 142 of the 222 boards keep their rule
   file (dev-v1 92 of 97, dev-v2 22 of 56, place-v1 13 of 34, place-v2 15 of 35). Whether a stored route of such a
   board may be scored again under the new release instead of being routed again is a ruling for the Referee (asked
   at the next PLAN); until then the 25 hours are an upper bound.
4. On "raise only": the human's sentence asks for a minimum, which needs the 56 boards with a RAISE; the 24
   LOWER-ONLY boards change because 4C also lets a router go down to the designer's width (point 2 is what that is
   worth on one board). My pick stays 4C as written (up and down) with 1B.
decision: accepted by the human on 2026-10-13
