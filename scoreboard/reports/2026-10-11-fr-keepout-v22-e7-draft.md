# DRAFT: fr-keepout@v22 under e7 against the e7 bar of fr-keepout@v21 (pcb-fq8p)

Status: draft, NO verdict. Nothing in this file is a result until the report of the verdict step exists.
The two rule texts below are copied unchanged from the description of bead pcb-fq8p (updated 2026-10-11T22:30:49Z) by scoreboard/tools/bar_pairing.py prereg, before any row of the candidate was read. They are not changed afterwards (the tool refuses to rewrite them).

## Pairing (sha256 ecdf69dcb49f)

```text
RULE, fixed here before any row is read:
- Bar: per board v21's e6 bar as published (the mean of its 3 A/A runs). Floors: dev-v2 real .005145, dev-v1 real
  .005, synthetic .005. All numbers within e6, per suite.
- line_gain: program.md's Gain rules on dev-v2's real boards (rule 1 needs +.01 mean T2 here; rules 2 and 3 as
  written, with their re-run). A new T0 or T1 failure, or a synthetic mean T2 on dev-v1 down by more than .005, is
  never a gain.
- Re-run set, fixed now: the 6 treated boards (pcbench__cat-trainer_teensy_base_pcb,
  pcbench__4_digit_hex_display_4_digit_display, pcbench__NRC2016_usb_sio, pcbench__srambo_1_srambo_1,
  pcbench__kitspace_dropbot-front-panel, pcbench__kitspace_120-channel-test-board), once each, plus, as rule 3
  says, any real board that falls by more than max(0.03, 3 x its spread), once. No other re-run.
- Two verdicts, as in v21's report: line_gain (yes or no, and by which rule) and rule A (promote or reject).
- dev-v1 guards: v22 treats none of its boards, so a difference there is run-to-run; report it against the floor.
```

## Re-run rule (sha256 3ea05a0d18e8)

```text
- Re-run set, fixed now: the 6 treated boards (pcbench__cat-trainer_teensy_base_pcb,
  pcbench__4_digit_hex_display_4_digit_display, pcbench__NRC2016_usb_sio, pcbench__srambo_1_srambo_1,
  pcbench__kitspace_dropbot-front-panel, pcbench__kitspace_120-channel-test-board), once each, plus, as rule 3
  says, any real board that falls by more than max(0.03, 3 x its spread), once. No other re-run.
```

## Reading rules under e7 (Referee, written before any v22 tier was read)

The bead's RULE above and the e7 spec in its note of PLAN c20261011-094536 (items 1 to 3) win over this text.
R1. Rows. dev-v2: the first row of each of the 56 boards is its row in runs/eval/fr-keepout@v22-e7-c1/dev-v2 (54
    stored rows scored again under e7 + 2 fresh rows). The second row of the six treated boards is their row in
    runs/eval/fr-keepout@v22-e7-rr/dev-v2. dev-v1: one row per board, runs/eval/fr-keepout@v22-e7-c1/dev (97).
    Bar: per board the mean of v21's 3 composed e7 runs (scoreboard/baselines/fr-keepout-v21-e7-<suite>.json).
    Floors: scoreboard/noise/e7-<suite>.json.
R2. A row's values are eval.compare.board_value of that one row (release e7); T2 of an error row is 0. A board's
    T2 is the mean of its rows: two for the six and for a re-run fall board, one for every other board.
R3. threshold(board) = max(0.03, 3 x the board's spread in the bar file).
R4. Fall list (rule 3's re-run), from first rows only, before any second row is opened (step `falls`): every
    dev-v2 board outside the six whose first-row T2 is below its bar T2 by more than its threshold. Each is routed
    once (the fresh job's one-board command, in the foreground, one at a time, beside no other routing). More than
    3: stop, bead note, no verdict. The two boards whose first row is itself a fresh e7 row (prog-cc-100mA,
    badge2016) are re-run like any other board if they fall: program.md's "a board that falls further is re-run
    once" has no exception, and I read the note's "has no fresh e7 row" as naming the six, whose re-run exists.
    The six are never on the list: their second row exists whatever the first row is. No dev-v1 board is re-run.
R5. A board with two rows: rise = both rows above the bar by more than the threshold; fall = both rows below it by
    more than the threshold; up by 0.10 = both rows at bar + 0.10 or more; became clean = v21 clean in 0 of its 3
    runs and v22 clean in both rows; became unclean = v21 clean in 3 of 3 and v22 clean in neither row.
R6. A board with one row (untreated, not on the fall list) cannot count as up by 0.10, as a rise or as became
    clean: each needs the re-run's confirmation and the fixed re-run set gives none. If its one row is not clean
    where v21 was clean in all 3 runs it is listed as "not clean in its one row" and it BLOCKS rule 2 (the
    stricter reading: "none becomes unclean" cannot be confirmed away without a re-run the rule does not allow).
R7. Gain rules on dev-v2's 56 real boards:
    rule 1: mean T2 - bar mean >= max(real noise floor, min(0.01, (1 - bar mean) / 4));
    rule 2: 2 or more boards became clean (R5), none became unclean (R5), none blocks (R6);
    rule 3: a board up by 0.10 in both rows (R5) and no board with a fall (R5).
    Never a gain: a board of either suite whose bar has no T0 failure (no short) in any run and whose v22 row,
    any of them, has a T0 failure (a short); or dev-v1's synthetic mean T2 below the bar's by more than the
    synthetic floor. line_gain = yes if a rule holds and no never item does, else no.
    The same arithmetic on dev-v1's 7 real boards is printed as information (one row each, so R6 applies).
R8. Rule A: eval.compare.decide as released, per suite. A = every v22 row of the suite (first and second rows),
    B = the rows of v21's 3 composed runs named in scoreboard/champions.json (sha256 checked, cross-checked
    against the bar file), role from the run meta (dev-v2 "dev", dev-v1 "guard"). Overall: "promote, pending
    hidden test" only if dev-v2 says promote and dev-v1 does not say reject; otherwise dev-v2's decision (or
    "no promote: guard suite rejects"). No hidden-test call follows from this task either way.
R9. An evaluator error row counts as the board rule counts it (T0 failure, T2 = 0). If one exists, both verdicts
    are also printed without the error boards: arithmetic only, not a verdict.
R10. Load window. The stored first run was routed 06:04 to 07:34 beside other work from 06:46 to 07:26 (bead
    notes). The window boards come from file times only (scoreboard/tools/load_window.py, window 06:46:00 to
    07:26:00). No row is dropped or replaced for load: no rule says when. A window board that falls gets R4's
    re-run like any other; a treated window board has its second row already. Printed as information: the number
    of window boards, how many are among the six, and how many untreated window boards have a first row below or
    above their bar by more than their threshold.
R11. Witness that the switch was on: the smallest untyped "(clearance N)" of each treated board's stored
    board.dsn, first run and re-run, must be 210 (264 on 120-channel-test-board) and above v21's stored value;
    on 3 untreated boards (the first 3 in the bar file's order that are neither treated nor fresh) it must equal
    v21's stored value. A miss stops the verdict.
