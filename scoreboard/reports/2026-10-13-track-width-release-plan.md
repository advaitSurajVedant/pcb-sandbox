# Track-width release: rulings and the plan (task pcb-n0h7, step 1)

INFORMATIONAL, no score (Referee, 2026-10-13; counts made 14:15 to 14:23). Nothing routed, no row scored, no tier read, no file under eval/ changed.
Sources: [H] runs/referee/pcb-n0h7/hours.json and minwidth.tsv (hours.py, `--check` same); [T] scoreboard/reports/2026-10-13-track-width-limits.md; [R] comms/rfc/2026-10-13-track-width-rule.md. The whole ruling: the note on pcb-n0h7 that starts RULING.

## (b) Stored routed boards of the boards whose rule file stays

- COUNT CORRECTED. [R] line 147 has the generator write the class widths AND the board minimum. The input's minimum is below the designer's narrowest track of the board on 99 of 222 boards (dev-v1 6, dev-v2 41, place-v1 26, place-v2 26; above on 0) [H]. So 120 boards change (7, 52, 31, 30) and 102 stay (90, 4, 3, 5); the 80 and 142 of [T] count class widths only.
- Router versions (dev suites): NO. The candidate's router/ runs in a worktree at the release commit (eval/jobs/aa_runs.py:119, 124) and executes the release's eval code; eval/metrics.py changes.
- Placement and search versions, same version at the same commit: MAY in principle (placer from its commit's archive, eval/place_suite.py:9; route from the pin's tree, eval/e2e.py:14-15; neither holds the release's eval), under five conditions (RULING 2). NOT USED at this release.
- Floors and bars: NO. Whole fresh runs, 3 a suite (my brief: the champion's 3 runs after any suite change).
- RULED: no composed rows anywhere. On the deciding suites 4 of 56 and 5 of 35 boards stay; a composed mean mixes days and cannot show a wave's load on the time-bound boards.
- Hours = sum of each board's stored seconds in the published runs [H] (dev runs one board at a time; place runs 4 at a time, so their clock time is below the sum):

| suite | readings counted | all boards | only the 120 that change | only the 80 (class widths alone) |
|---|---|---|---|---|
| dev-v2 | v21 3 runs; v22 and v23 run + re-run | 7.61 | 6.62 | 5.18 |
| dev-v1 | v21 3 runs; v22 and v23 one run | 1.20 | 0.48 | 0.44 |
| place-v1 | grid 3; placement-v4 3; joint-search-v2 run + re-run | 5.18 | 5.05 | 3.79 |
| place-v2 | grid 3; placement-v4 3; joint-search-v2 3 | 12.97 | 10.75 | 8.94 |
| total | | 26.96 | 22.90 | 18.35 |

- Needed under the ruling: 25.36 h (26.96 less fr-keepout-v22's 1.60, no longer a line's best) = floors and bars 10.50 + the three lines' bests 14.86. Left out: joint-search-v3 (about 8.25), placement-v6 (about 4.08), a fix version of the pin, re-runs of noisy boards, scoring, canary gates, the hidden test.

## (c) Letter 1 as one switch

- (i) The file is THE SAME under 1A and 1B (the lead's reading confirmed) when the generator always writes both parts: each net's class width = the designer's narrowest on that net (no designer track: the board's narrowest), and rules.min_track_width = the designer's narrowest on the board.
- (ii) The scorer's limit for a net. 1A: width_floor(input) = max(the input's min_track_width, 0.1), eval/metrics.py:224-231, today's code unchanged. 1B: the larger of that and the class width of the piece's net in the INPUT project file, new code in own_checks (eval/metrics.py:234; type eval_track_width at :291). One constant picks; the patch carries, tests and canaries both.
- (iii) A later change of the letter needs NO route (confirmed): no fr-keepout code calls own_checks or width_floor (git grep at f5d8428 and 4e90a05: none); the pin reads the minimum itself (f5d8428 router/fr_keepout/keepout.py:116-129, 197-204; __main__.py:83; stitch.py:177). It costs an evaluator release of one constant, scoring again the release's stored routed boards (about 1.5 s a pair, e7's measure), the DRC JSON pass, floors and bars published again: about 5 Referee steps.
- One exception: a search registered after the release reads the letter of its own commit (router/search/loop.py:37, 48); its routes stay its rows.

## (d) The steps to a recorded release

| step | what | files | role | routing hours [H] | Referee steps (estimate) |
|---|---|---|---|---|---|
| S2 | PATCH ONLY of the evaluator part: the limit constant (board or net), the neck check with the designer's-neck exception, the generator frozen in eval/ (own reader of old-form designer boards, join by pad), canaries (under the board limit, under the net limit, a neck, a neck the designer has = not flagged, a rule file the candidate edited), tests | eval/metrics.py, a new eval/ generator file, eval/canaries/, eval/tests/ (test_p1_release pins too), eval/PROTOCOL.md; as a patch under runs/referee/, nothing applied | Referee | 0 | 2 |
| S3 | check of the patch; the release request (names; letter 1 if still open) | comms/reviews/, comms/rfc/ | lead, Referee, human | 0 | 1 |
| S4 | apply = content commit; then the RELEASES lines; eval/VERSION | eval/, eval/RELEASES; eval/VERSION is the human's | Referee, human | 0 | 2 |
| S5 | the four suites: the old files copied, ONLY input.kicad_pro rewritten (no fresh conversion: converted boards are not byte-reproducible), new manifests with hashes and each board's designer-neck nets | new eval/suites/ files and boards roots; successors of eval/make_place_v1.py, eval/make_place_v2.py, eval/place_v1_make_input.py | Referee | 0 (minutes) | 2 |
| S6 | successors of the tree rules and suite hashes (place-v2 tree rule, both section-6 tools, tools with a constant e7) | scoreboard/tools/, scoreboard/tests/ | Referee | 0 | 2 |
| S7 | the hidden-test part (below); may run beside S8 | eval/holdout.py, eval/holdout_place.py, eval/tests/; tools/holdout only by the human | Referee, human | 0 | 2 + a plumbing |
| S8 | floors and bars: the champion's 3 runs a suite (v21 on dev-v2 3.96 and dev-v1 0.72; grid on place-v1 2.41 and place-v2 3.41), noisy boards twice, noise files | scoreboard/noise/, runs/ | Referee | 10.50 | 12 |
| S9 | each line's best: fr-keepout-v23 (2.29 + 0.24), placement-v4 (2.89 + 1.19), joint-search-v2 (6.67 + 1.58), verdicts | scoreboard/reports/ | Referee | 14.86 | 16 |
| S10 | the deferred work under the new release: joint-search-v3 (pcb-3gda), placement-v6 (pcb-c1ii), section 6 (pcb-r7bm) | their beads | Referee | about 12.3 | as their beads say |

- S5's controls: the generator's widths equal the limit table on 7455 of 7455 nets [T]; the DSN KiCad exports from each new file names each net's width (the router's real input; not checked in [R]); the designers' boards read 0 under both letters and under the neck check; every canary flagged; every .kicad_pcb and fixed.json byte-equal to the old suite's.
- Before S8 the lead says whether the pin stays f5d8428: a pin moved later means both placement suites again (18.15 of the stored hours).
- NAMES I propose (eval/VERSION is the human's): evaluator e8; suites dev-v1-w1, dev-v2-w1, place-v1-w1, place-v2-w1 (same boards and ids, files added only, the old suites stay in git); hidden-test path h3. One request, one RELEASES line each.
- WAVE READINGS FOR S6 AND S8 TO S10 (added 2026-10-13 by pcb-kjca; the facts: scoreboard/reports/2026-10-13-wave-post-reading-check.md; nothing else in this plan changed, its sha256 before the addition 9109f7506def77b3). Under e7 the reading after a wave held git status of eval/ and the rows' status fields only; the archive blob check and the tree reading sat in the reading before a wave. So a wave was covered by the next wave's pre reading, and the last wave of the grid's and placement-v4's runs by no reading of its own run. For the new release: (a) S6's recorders make post = the rows' status fields + the SAME tree_checks() the pre reading calls (every archive tree the run executes, blob for blob: the pinned router's, and the placer's or the search's; the tree rule; git status of eval/), stored under the post label with its not_as_written list and the HEAD commit, for every wave and for `summary`. Every post, not one closing check: a run can end at any wave (a LOADED stop, a step that runs out), so the last wave is not known when it starts. (b) A post whose tree reading fails returns nonzero and its wave's rows are set aside unread, as a LOADED wave's are. (c) Every run-report generator of the release stops, and writes no report, when a wave's post lacks one of the three parts, names a failure, or is stamped before the rows file's last write. (d) S6's tests, which must fail on the e7 shape: a made-up record whose last post holds status only makes (c) stop; the same record with the full post passes; a failing tree reading at post sets the wave aside. (e) A report says "before and after every wave" only of a part both readings hold. No e7 recorder is edited for this: none is loaded by the new waves (each stops on a tree whose eval/VERSION is not e7), so the change is S6's, in the successors. Cost: about a second a wave by the e7 stamps (the search's full reading after its last wave, the rows file and the post reading carry the same second).

## The hidden-test part

- What changes: after each hidden board is prepared (eval/holdout.py:127; the second save writes the project rules, :18-20) the frozen generator reads the designer's board in that board's folder and writes class widths and minimum into the prepared copy under PCB_HOLDOUT_OUT; both sides route on that file; the neck exceptions go to the scorer. The same in eval/holdout_place.py. A board whose designer's board is missing or unreadable ends the run as an error before any route (an error is not a run of the month, tools/holdout:22), never a silent fall-back.
- What only the human can give: (1) the name and form of the designer's board in a hidden folder. The documented layout names unrouted.kicad_pcb, unrouted.dsn, metadata.normalized.json (eval/holdout.py:4; tools/holdout:7); a dev-pool folder, which a plumbing copies (tools/holdout:86-87), holds also board-manifest.json and ground_truth.json and no routed .kicad_pcb (ls of one pool folder). If the routing is ground_truth.json, the generator needs a reader for it, proved on the dev pool against [T] first. (2) A patch of tools/holdout, as a file with cases, only if the designer's board is not inside each board's folder or the plumbing sample does not carry it. (3) How many hidden folders hold that file: the human's own count; I never list that folder.
- Checked WITHOUT October's last run (3 of 4 used): tests on made-up folders outside the tool (the stand-in runner of h1), then a plumbing with 4 named pool boards (dev boards only, tools/holdout:48; the month counts only jobs of mode run, tools/holdout:73). PASSED needs a summary line that starts with the width step's counts (boards with a designer's board = boards kept, nets written, 0 missing) and, on one pool board, a route whose narrowest track on each net is at or above the written width. The real run is not used as a probe.

## Left for the lead to overrule

P1 the minimum is written (else 142 stay and 18.35 h, but a router is not held to the board's narrowest on 99 boards); P2 no composed rows; P3 fr-keepout-v22 not measured again; P4 the names; P5 the pin stays f5d8428; P6 dev-v1's planted references count as the designer's (0 of 90 change either way); P7 the constant is set at apply time by the human's answer, else 1A; P8 placement-v5 and joint-search-v1 not measured again.
