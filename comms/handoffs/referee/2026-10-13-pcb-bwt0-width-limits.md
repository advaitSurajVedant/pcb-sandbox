# Handoff: referee, 2026-10-13, pcb-bwt0 (the width limit table of the four suites)

Cycle 20261013-112236-c1. Task pcb-bwt0 is CLOSED with the word TABLED (all four suites). About 33 calls, clock
11:46 to 11:57. Nothing was routed, no placer ran, no row and no tier was read, no file under eval/ was edited, no
suite file and no project file was changed, no joint-search-v3 file was opened, no hidden-test call, no promotion.
Every number below is informational. pcb-3gda and pcb-r7bm stay in progress, untouched; pcb-3gda item 1 was not
started (the lead's order).

## Result

222 of 222 suite boards are tabled, 7455 nets with a pad key, and every one of them joins a net of the reference
board by pad. No board is without a reference, no reference is without a track, no input project file is unreadable,
every input file has the manifest's hash.

| suite | boards | change (4C with 1B) | of them: a width rises | only lower | only through the fall-back | stay | change under 1A |
|---|---|---|---|---|---|---|---|
| dev-v1 | 97 | 5 | 5 | 0 | 0 | 92 | 2 |
| dev-v2 | 56 | 34 | 24 | 10 | 1 | 22 | 4 |
| place-v1 | 34 | 21 | 17 | 4 | 1 | 13 | 3 |
| place-v2 | 35 | 20 | 10 | 10 | 3 | 15 | 2 |

- dev-v1: all 5 changing boards are among its 7 real boards; 0 of the 90 planted boards change (every net SAME).
- Every board that stays reads all_same (each net's given width is within 0.001 mm of its limit); the names are in
  the report (dev-v1's 92 in the .json).
- UNDER-MIN: 0 nets on every suite (no limit is below the input rule file's own minimum, nor below today's floor).
- Nets by direction (RAISE, LOWER, SAME): dev-v1 59, 43, 653; dev-v2 351, 134, 3142; place-v1 244, 48, 1103;
  place-v2 200, 179, 1299. Limit source BOARD (the fall-back): 34, 707, 180, 224 nets.

## Controls

- a PASS, both ways: every net pcb-r4xs names GIVEN-NARROWER reads RAISE and every GIVEN-WIDER reads LOWER (dev-v2
  296 and 50; place-v2 191 and 100 for joint-search-v2 run 1, the same for placement-v4 run 1, 169 and 87 for the
  grid run); 0 misses; and no table net with source NET that reads RAISE or LOWER on the boards those runs counted
  (56, 35, 35, 25) is missing from the earlier file. No project file had to be compared.
- b PASS: 0 of 72524 reference pieces are narrower than their own net's limit (4216, 40406, 12688, 15214).
- c PASS: the riser's 56 nets read LOWER with limits 0.275 mm on 45, 0.25 on 9, 0.3 on 2, given 0.5 on all. The
  table holds 89 nets on that board, all LOWER (56 source NET, 33 source BOARD).
- d: `scoreboard/tests/test_track_width_limits.py`, 7 tests. All scoreboard tests: 549 passed, 0 failed, 1 skipped
  (the known skip of test_champion_run.py); `track_width_readings.py --check` on runs/referee/pcb-r4xs/ still
  passes (that file was not touched).

## What I did that the brief did not say (for your word)

1. dev-v1's 7 real boards have no file under runs/fixtures/. I tabled them from the suite's own reference
   (runs/suites/dev/<id>/reference.kicad_pcb, the KiCad resave of the designer's routed source, accepted by the
   manifest's reference_sha256) under a kind of its own, SUITE-REFERENCE. The rule is in the tool's head and was
   written before the first table. If you want them read as NO-REFERENCE instead, dev-v1 reads 0 of 97.
2. One count was added AFTER the first table was read: boards that change only through the fall-back (summary.json
   only). No rule and no table column changed; both tables kept their sha256 (limits.tsv 3300d1ae, boards.tsv
   3c2bbb2e; the first summary is kept as summary.first.json).
3. Extra columns beyond your list: under_floor in limits.tsv; NO-GIVEN, UNDER-FLOOR, no_key_nets, reference_pieces,
   status at the end of boards.tsv.
4. Two of my made-up-board tests failed at first on my own expected counts (I had miscounted by hand); I recounted
   each case by hand before changing the expectation, the tool was not changed for it.

## Limits of the controls (do not read more into them)

- Control b is 0 by construction where a net joins itself: it checks the code path (the test shows it reads 2 when
  the join is wrong), it is not independent evidence about the boards.
- Control a covers source-NET nets on dev-v2 and place-v2 only. The directions of the 1145 fall-back nets, and all of
  dev-v1 and place-v1, have no earlier count to stand against: they rest on the tests and on the same code.
- The dev inputs were read in the main tree (runs/suites/dev, dev-v2); the manifest hashes accepted all 153, so the
  tree does not matter for the table.

## Facts from the table that touch earlier words (no ruling, you asked for none)

- Boards an earlier word rests on: bobc_matrix_clock (place-v2) STAYS, pcbench__mearm-base-pcb_ServoPCB (dev-v2)
  STAYS; NavigationThing_NavigationThing (place-v2) changes (RAISE on 16 of 27 nets); kitspace_aquarius (place-v1)
  changes (RAISE 4, LOWER 2 of 63).
- "With at least one RAISE" is what a raise-only patch would change (the human's rule needs no lowering): 5, 24,
  17, 10 boards. The 4C wording (the designer's widths written in, up and down) gives 5, 34, 21, 20.

## Files

- Tool `scoreboard/tools/track_width_limits.py` (rules in its head; imports the readings tool, copies nothing),
  cfg `runs/referee/pcb-bwt0/cfg.json`; `--check` counts again and compares.
- `runs/referee/pcb-bwt0/`: limits.tsv (7455 rows), boards.tsv (222 rows), summary.json, summary.first.json,
  controls.py and controls.json, report.py (`--check` generates the report again and compares), rfc_section.md.
- Report `scoreboard/reports/2026-10-13-track-width-limits.md` and `.json`.
- Request: 12 lines appended at the end of `comms/rfc/2026-10-13-track-width-rule.md` under "## Limits table";
  nothing above it changed.

## Next (yours to order)

1. pcb-3gda item 1 by your RUNS RULE (starts at my next step unless the human answers 4B or 4C first).
2. If you want a ruling on whether stored rows of the boards that stay could stand: the stay lists are in the report.
3. After the human's letters: the patch order can start from limits.tsv; the tool is frozen as it stands.
