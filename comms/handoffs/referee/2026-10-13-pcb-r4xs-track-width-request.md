# Handoff: referee, 2026-10-13, pcb-r4xs (the track-width rule as a request for the human: counted and drafted)

Cycle 20261013-104924-c1. Task pcb-r4xs is CLOSED with the word DRAFTED. About 40 calls. Nothing was routed, no
row was scored again or changed, no tier of a row was read (only a row's board name and routed-file sha256), no
eval/ file was edited, no joint-search-v3 file was opened, no hidden-test call, no promotion. pcb-3gda and pcb-r7bm
stay in progress, untouched.

## First: the lead's sentence to the human is RIGHT

The scorer under e7 checks a new track's width only against max(the input project file's min_track_width, 0.1 mm):
`eval/metrics.py` width_floor (lines 224 to 231), own_checks (lines 280 to 292, type eval_track_width). Such a track
counts in T3 (line 353) and its copper is deleted before the legal completion is counted (line 363). KiCad's own
track_width type is forced to error (line 28). No file under eval/ reads the designer's widths.

## State

- **Request:** `comms/rfc/2026-10-13-track-width-rule.md` (status open; lead task pcb-nba7). Four questions, one
  letter each; my set is 1B (net by net, falling back to the board's narrowest), 2A (illegal copper), 3C (no neck
  except on a net where the designer's own board has one), 4C (the designer's widths written into each suite board's
  rule file, up and down).
- **Counter:** `scoreboard/tools/track_width_readings.py` (rules in its head, written before the first count; cfg
  file; `--check` counts again), test `scoreboard/tests/test_track_width_readings.py` (8 passed). All scoreboard
  tests: 542 passed, 1 skipped.
- **Counts:** `runs/referee/pcb-r4xs/` (cfg.json, counts.json, nets.tsv, overlap.json, riser.json, patterns.json;
  the small scripts beside them). Whole count: 2 seconds.

## Numbers (place-v2 joint-search-v2 run 1 | dev-v2 v21 run c1; boards / nets / pieces)

- R1-BOARD 2 / 84 / 980 | 5 / 81 / 1066. R1-NET 13 / 202 / 2454 | 27 / 301 / 2534. R2-NET 5 / 22 / 177 | 11 / 27 / 370.
  R2-NECK (my cheap R2-PATH) 3 / 10 / 29 | 4 / 10 / 36. R2-NECK-REL 3 / 9 / 27 | 4 / 10 / 36.
  placement-v4 run 1 and the grid run aa1 read alike (the table in the request).
- CONTROL, the designers' own boards: R1 0 on all 35 and all 56 (as it must). R2-NET fires on 17 of 35 (143 nets) |
  32 of 56 (181 nets); R2-NECK on 13 of 35 (57 nets) | 20 of 56 (61 nets). So neither plain R2 reading passes the
  reference boards; the -REL reading does by definition.
- Join by pad: 1678 of 1678 | 3627 of 3627 nets join, none unjoined (by name the builder had unjoined nets).
  The board counts of R1-BOARD, R1-NET, R2-NET and the 143 | 181 equal the builder's and your predictions.
- Upper bounds of the fall in mean T2 if flagged copper stops counting (every connection of a flagged net taken as
  lost; NOT a score): R1-NET .1548 | .1736, R1-BOARD .0561 | .0801, R2-NECK-REL .0271 | .0159.
- Cause of R1-NET: 184 of 202 | 287 of 301 flagged nets have a class width in the project file BELOW the designer's
  narrowest on that net; the router's own narrowing is 18 | 14 nets on 4 | 6 boards.
- The other direction: the class width is ABOVE the designer's narrowest on 100 nets of 9 boards | 50 nets of 17.
  The riser board: 56 nets, each given 0.5 mm; the designer's narrowest is 0.275 mm on 45, 0.25 on 9, 0.3 on 2.

## What survives (your question before the 7 hours of runs)

- R2 in any reading, and R1 with the scorer alone (4A) or with a width table beside the inputs (4B): NO new routes.
  Stored boards are scored again; the joint-search-v3 runs made under e7 would be scored again too. 151 of 151
  routed files I read have the sha256 their row names (the grid's 10 no-fit boards have no routed board).
- R1 with the widths written into the suite boards (4C, my pick): EVERY row needs new routes on new suites, the
  joint-search-v3 runs included. Runs made before it answer e7's questions only (the line_gain word, the put-up
  rule); a promotion decided on them would rest on inputs the human's rule replaces. Whether run 1 starts before
  the human answers is yours.

## For your word

- a. My set costs the most routing (my estimate: about 25 hours, 30 to 40 Referee steps; from earlier clock times,
  NOT measured). 4B is the cheaper pick and is named as the fallback in the request. Change the pick if you see it
  otherwise before it goes to the human.
- b. The hidden test: the rule needs the designer's widths of the hidden boards. I never open that folder; the
  request asks the human whether each hidden board comes with its designer's routed original.
- c. NOT RESOLVED: the builder's table says the riser's router was given class width 0.3 on 28 nets; the project
  file beside the routed board gives all 56 of my GIVEN-WIDER nets 0.5 mm (your count says 0.5 too). I did not read
  the DSN. Every project file holds one pattern a net, each naming a net exactly (patterns.json), so my lookup does
  not miss names.
- d. NOT MEASURED: place-v1, dev-v1 (its synthetic boards have no designer board), runs 2 and 3 of any version, the
  true pad-to-pad R2-PATH (limits of the neck reading are in the tool's head). NOT CHECKED: whether T0 compares
  class widths between input and routed board.
- e. For a patch: eval/geom.py reads neither (module ...) footprints nor unquoted net names (80 on the riser's
  file); the tool carries its own two resolvers. A frozen table or 4C keeps old-form files out of the scorer.
- f. runs/builder/riser-designer-width/result.json did not exist at 11:12; not cited.

## Next

1. pcb-3gda item 1, as its notes fix it (tree rule first, the verdict tool tried on made-up records, the recorder,
   run 1 in two steps), unless you hold the runs for the human's answer.
2. pcb-r7bm step 2 beside a wave of run 1 (rules step before run step, never its test suite).
3. pcb-c1ii behind them.
4. After the human's answer to the request: the patch order (a release request with the diff), not before.
