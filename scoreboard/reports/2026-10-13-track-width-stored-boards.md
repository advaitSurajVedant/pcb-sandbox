# Track-width release, step 4: the patched scorer on the builder's 18 stored trial boards

Referee, 2026-10-13 (clock at the table step: 18:47), pcb-n0h7 step 4, ordered at PLAN c20261013-174018.

INFORMATIONAL. No row is scored or published, no verdict, no floor. Nothing was routed. Nothing under eval/ or
tools/ of the main tree changed. The hidden-test tool was not called. The evaluator in force stays e7. The scorer
read here is the side copy runs/referee/pcb-n0h7/s4-dryrun/wt (patch sha256 4a4aa07a + version file e8), checked
before the first call: the patch reverse-applies on it without a reject, 8 changed paths under eval/.

## The two words

**Word 1 = AGREE.** On all 18 rows the patched scorer, given the release's generated files (form i) under letter
1B, refuses for width exactly the builder's thin_pieces_1B and closes exactly the builder's C_1B connections.
Sums over the 9 boards: side off 419 pieces refused, 928 of 1063 connections closed; side on 58 pieces, 947 of
1063. They are the same pieces, not only the same counts (compared by id: 0 pieces on one side only). No SCORER
row: in 108 scorer calls the check against PROTOCOL section 12 found 0 pieces refused at or above their limit and
0 pieces kept below it. The request to the human need not be withdrawn on this reading.

**Word 2 = C-DIFFERS, on 4 rows (2 boards), under letter 1B only.** What the lead told the human holds as
measured on all 18 rows and both letters: without the designer's widths (form ii) the row's detail reads
neck_check false, track_width_limit = the letter, the floor is the board's own minimum (0.2 mm on 14 rows, 0.1524
on 4), and every refused piece is below a width the board's own rule file names (0 against it). The word fails on
its last condition, "no piece is refused in form ii that form i keeps":

| board | side | refused only in form ii (1B) | closed form ii (1B) | closed form i (1B) | required |
|---|---|---|---|---|---|
| WeatherSpot_Weather_station_unit | off | 301 | 18 | 89 | 94 |
| WeatherSpot_Weather_station_unit | on | 347 | 18 | 89 | 94 |
| wavegen_wavegen-alt | off | 40 | 128 | 134 | 146 |
| wavegen_wavegen-alt | on | 40 | 128 | 134 | 146 |

Cause: on these two boards, and only on them among the 9, the board's own rule file names a class width ABOVE
what the designer drew (0.254 mm against tracks of 0.2032 and 0.1906 mm); the generator lowers 27 and 18 nets
there, and the stored routes were made from the lowered widths. Under letter 1A no piece is refused only in form
ii on any row.

What the rows add to the sentence (the sentence is the lead's to correct): the board's own widths are not always
the laxer ones. Under default C with letter 1B a hidden board is held to its own class widths. On 4 of the 9
boards that is laxer than a suite board's rule (form ii refuses 0 pieces where form i refuses 64 and 12 on
NavigationThing, 37 and 0 on TMC261-stepstick, 158 and 0 on avr_frs_shield, 17 and 3 on iCE40-IO); on 2 boards it
is stricter (the table above). The 301, 347 and 40 are NOT a forecast of a hidden run: a route made from the
board's own file sees the own widths; these routes saw the generator's.

## What was done

One tool, runs/referee/pcb-n0h7/step4/stored.py, its rules written in its docstring before the first scorer call.
For each of the 9 boards the patch's frozen generator (eval.widths.generate in the side copy) wrote the project
file and the necks file into a scratch folder from the suite's input and the designer's board. For each of the 18
stored routed boards the scorer's input was a copy of the trial's placed board with, beside it:

- form i: the generator's project file and necks file;
- form ii: the suite's own project file byte for byte, no necks file (a hidden board under default C);
- form in: the generator's project file without the necks file, and form t: the trial's own project file without
  a necks file. Both are cause controls, read under 1B only, beyond the two forms ordered.

Letters: metrics.WIDTH_LIMIT set to 1B or 1A in the worker before tiers() (the constant is read there only).
108 calls, 0 error rows. W = pieces refused for width (eval_track_width, the scorer's own check, full list),
N = pieces refused by the thin-then-wide check (eval_track_neck), closed = detail.required minus
detail.unconnected_legal, after every deletion the scorer makes.

## The table (18 rows; the full file is runs/referee/pcb-n0h7/step4/table.tsv)

Table 1: form i (the generator's files) against the builder's table.

| board | side | W 1B | N 1B | closed 1B | builder thin 1B | builder C 1B | W 1A | N 1A | closed 1A | builder thin 1A | builder C 1A | required | rule file equal (nets differing, minimum equal) | W in / t (1B) | closed in / t (1B) | row |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FlashProgrammer_flash_programmer | off | 0 | 0 | 127 | 0 | 127 | 0 | 0 | 127 | 0 | 127 | 141 | True (0, True) | 0 / 0 | 127 / 127 | AGREE |
| FlashProgrammer_flash_programmer | on | 0 | 0 | 124 | 0 | 124 | 0 | 0 | 124 | 0 | 124 | 141 | True (0, True) | 0 / 0 | 124 / 124 | AGREE |
| NavigationThing_NavigationThing | off | 64 | 0 | 80 | 64 | 80 | 0 | 6 | 84 | 0 | 85 | 90 | True (0, True) | 64 / 64 | 80 / 80 | AGREE |
| NavigationThing_NavigationThing | on | 12 | 0 | 83 | 12 | 83 | 0 | 8 | 84 | 0 | 85 | 90 | True (0, True) | 12 / 12 | 83 / 83 | AGREE |
| TMC261-stepstick_TMC261-stepstick-v1.1 | off | 37 | 0 | 167 | 37 | 167 | 0 | 0 | 173 | 0 | 173 | 242 | True (0, True) | 37 / 37 | 167 / 167 | AGREE |
| TMC261-stepstick_TMC261-stepstick-v1.1 | on | 0 | 0 | 179 | 0 | 179 | 0 | 0 | 179 | 0 | 179 | 242 | True (0, True) | 0 / 0 | 179 / 179 | AGREE |
| WeatherSpot_Weather_station_unit | off | 5 | 0 | 89 | 5 | 89 | 0 | 2 | 90 | 0 | 90 | 94 | True (0, True) | 5 / 5 | 89 / 89 | AGREE |
| WeatherSpot_Weather_station_unit | on | 7 | 0 | 89 | 7 | 89 | 0 | 2 | 90 | 0 | 90 | 94 | True (0, True) | 7 / 7 | 89 / 89 | AGREE |
| avr_frs_shield_avr_frs | off | 158 | 0 | 55 | 158 | 55 | 0 | 0 | 61 | 0 | 61 | 62 | True (0, True) | 158 / 158 | 55 / 55 | AGREE |
| avr_frs_shield_avr_frs | on | 0 | 0 | 56 | 0 | 56 | 0 | 0 | 56 | 0 | 56 | 62 | True (0, True) | 0 / 0 | 56 / 56 | AGREE |
| clock_cb2 | off | 102 | 0 | 106 | 102 | 106 | 0 | 0 | 112 | 0 | 112 | 113 | True (0, True) | 102 / 102 | 106 / 106 | AGREE |
| clock_cb2 | on | 0 | 0 | 112 | 0 | 112 | 0 | 0 | 112 | 0 | 112 | 113 | True (0, True) | 0 / 0 | 112 / 112 | AGREE |
| iCE40-IO_ICE40-IO_Rev_A | off | 17 | 0 | 103 | 17 | 103 | 0 | 0 | 106 | 0 | 106 | 108 | True (0, True) | 17 / 17 | 103 / 103 | AGREE |
| iCE40-IO_ICE40-IO_Rev_A | on | 3 | 0 | 103 | 3 | 103 | 0 | 0 | 105 | 0 | 105 | 108 | True (0, True) | 3 / 3 | 103 / 103 | AGREE |
| phone_rtty_interface_phone_rtty_rev_b | off | 0 | 0 | 67 | 0 | 67 | 0 | 0 | 67 | 0 | 67 | 67 | True (0, True) | 0 / 0 | 67 / 67 | AGREE |
| phone_rtty_interface_phone_rtty_rev_b | on | 0 | 0 | 67 | 0 | 67 | 0 | 0 | 67 | 0 | 67 | 67 | True (0, True) | 0 / 0 | 67 / 67 | AGREE |
| wavegen_wavegen-alt | off | 36 | 0 | 134 | 36 | 134 | 0 | 16 | 139 | 0 | 145 | 146 | True (0, True) | 36 / 36 | 134 / 134 | AGREE |
| wavegen_wavegen-alt | on | 36 | 0 | 134 | 36 | 134 | 0 | 16 | 139 | 0 | 145 | 146 | True (0, True) | 36 / 36 | 134 / 134 | AGREE |

Table 2: form ii (the suite's own rule file, no necks file) against form i. Fields = detail.track_width_limit / detail.track_width_floor_mm / detail.neck_check.

| board | side | fields i 1B | fields i 1A | fields ii 1B | fields ii 1A | ii W 1B | ii closed 1B | ii W 1A | ii closed 1A | refused only in ii (1B, 1A) | ii same under both letters | row |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FlashProgrammer_flash_programmer | off | 1B/0.254/true | 1A/0.254/true | 1B/0.2/false | 1A/0.2/false | 0 | 127 | 0 | 127 | 0, 0 | True | OK |
| FlashProgrammer_flash_programmer | on | 1B/0.254/true | 1A/0.254/true | 1B/0.2/false | 1A/0.2/false | 0 | 124 | 0 | 124 | 0, 0 | True | OK |
| NavigationThing_NavigationThing | off | 1B/0.3/true | 1A/0.3/true | 1B/0.2/false | 1A/0.2/false | 0 | 85 | 0 | 85 | 0, 0 | True | OK |
| NavigationThing_NavigationThing | on | 1B/0.3/true | 1A/0.3/true | 1B/0.2/false | 1A/0.2/false | 0 | 85 | 0 | 85 | 0, 0 | True | OK |
| TMC261-stepstick_TMC261-stepstick-v1.1 | off | 1B/0.2032/true | 1A/0.2032/true | 1B/0.2/false | 1A/0.2/false | 0 | 173 | 0 | 173 | 0, 0 | True | OK |
| TMC261-stepstick_TMC261-stepstick-v1.1 | on | 1B/0.2032/true | 1A/0.2032/true | 1B/0.2/false | 1A/0.2/false | 0 | 179 | 0 | 179 | 0, 0 | True | OK |
| WeatherSpot_Weather_station_unit | off | 1B/0.2032/true | 1A/0.2032/true | 1B/0.1524/false | 1A/0.1524/false | 306 | 18 | 0 | 90 | 301, 0 | False | DIFFERS: 301 refused only in ii 1B |
| WeatherSpot_Weather_station_unit | on | 1B/0.2032/true | 1A/0.2032/true | 1B/0.1524/false | 1A/0.1524/false | 354 | 18 | 0 | 90 | 347, 0 | False | DIFFERS: 347 refused only in ii 1B |
| avr_frs_shield_avr_frs | off | 1B/0.25/true | 1A/0.25/true | 1B/0.2/false | 1A/0.2/false | 0 | 61 | 0 | 61 | 0, 0 | True | OK |
| avr_frs_shield_avr_frs | on | 1B/0.25/true | 1A/0.25/true | 1B/0.2/false | 1A/0.2/false | 0 | 56 | 0 | 56 | 0, 0 | True | OK |
| clock_cb2 | off | 1B/0.25/true | 1A/0.25/true | 1B/0.2/false | 1A/0.2/false | 102 | 106 | 0 | 112 | 0, 0 | False | OK |
| clock_cb2 | on | 1B/0.25/true | 1A/0.25/true | 1B/0.2/false | 1A/0.2/false | 0 | 112 | 0 | 112 | 0, 0 | True | OK |
| iCE40-IO_ICE40-IO_Rev_A | off | 1B/0.2032/true | 1A/0.2032/true | 1B/0.2/false | 1A/0.2/false | 0 | 106 | 0 | 106 | 0, 0 | True | OK |
| iCE40-IO_ICE40-IO_Rev_A | on | 1B/0.2032/true | 1A/0.2032/true | 1B/0.2/false | 1A/0.2/false | 0 | 105 | 0 | 105 | 0, 0 | True | OK |
| phone_rtty_interface_phone_rtty_rev_b | off | 1B/0.5/true | 1A/0.5/true | 1B/0.2/false | 1A/0.2/false | 0 | 67 | 0 | 67 | 0, 0 | True | OK |
| phone_rtty_interface_phone_rtty_rev_b | on | 1B/0.5/true | 1A/0.5/true | 1B/0.2/false | 1A/0.2/false | 0 | 67 | 0 | 67 | 0, 0 | True | OK |
| wavegen_wavegen-alt | off | 1B/0.1905/true | 1A/0.1905/true | 1B/0.1524/false | 1A/0.1524/false | 76 | 128 | 0 | 145 | 40, 0 | False | DIFFERS: 40 refused only in ii 1B |
| wavegen_wavegen-alt | on | 1B/0.1905/true | 1A/0.1905/true | 1B/0.1524/false | 1A/0.1524/false | 76 | 128 | 0 | 145 | 40, 0 | False | DIFFERS: 40 refused only in ii 1B |

## Readings beside the words

1. **Rule files.** The trial's rule file equals the generator's on 18 of 18 rows in every net's effective track
   width (0 nets differing) and in the board minimum, and the generator's widths equal the builder's limits.json on
   every net. It is not the same file in form: the trial's classes carry other names and more keys. So T0 reads
   true on 18 of 18 rows with the trial's own file (form t) and false on 18 of 18 in forms i, in and ii. T0 is no
   part of this reading; it means these stored boards can never stand as rows of the release.
2. **Letter 1A, form i (outside Word 1, which is fixed on 1B).** W equals the builder's thin_pieces_1A (0 on all
   18 rows), but closed differs from the builder's C_1A on 4 rows: NavigationThing 84 against 85 on both sides,
   wavegen 139 against 145 on both sides. Sums: 959 against 966 (off), 956 against 963 (on). Cause: under 1A the
   thin-then-wide check refuses N = 24 (off) and 26 (on) pieces (NavigationThing 6 and 8, WeatherSpot 2 and 2,
   wavegen 16 and 16), a rule the builder's tool does not have. Under 1B N is 0 on all 18 rows: every such piece
   is already refused for its width. The patch carries 1B; were letter 1 to become 1A, the builder's C_1A would
   read 7 connections a side too high on these boards.
3. **Sums for condition 4 of the lead's pin rule** (form i, letter 1B, over the 9 boards; the reading is the
   lead's): side off = the pin's command: W 419, N 0, closed 928 of 1063. Side on = fr-keepout-v24's switch: W 58,
   N 0, closed 947 of 1063. In numbers 58 < 419 and 947 >= 928. One route a side, so no noise reading; it stands
   only if the release applies patch 4a4aa07a unchanged.
4. **An observation, data for the builder, not an order.** wavegen's 36 refused pieces on each side are 0.2498 mm
   wide on nets limited at 0.254 mm (4 micrometres under); WeatherSpot's 7 on side on are 0.2488 mm against 0.254.
   Under 1A wavegen's 16 neck pieces are pieces of that same 0.2498 mm.

## The two answers

(a) **No.** eval/holdout.py and eval/holdout_place.py, as they stand in the side copy (the patch does not touch
them), print the run's meta line, one summary a side (errors, time-outs, T0 failures, shorts, clean rate, mean T3,
run time) and the verdict line; neither file names track_width_limit, neck_check, necks or widths. Under default C
step S7 must change eval/holdout.py (the summary a side: boards by detail.track_width_limit and by
detail.neck_check) and eval/holdout_place.py (its own summary lines; whether they come from holdout.py's function
I did not read). Read in the code, not run: holdout.py's prepare() makes a hidden board's project file by saving
the board twice with pcbnew, so "the board's own rule file" on that path is the file pcbnew writes.

(b) **No.** In form ii the two letters read the same (W, N, closed, T3) on 13 of 18 rows. They differ on 5:
WeatherSpot off and on, wavegen off and on, clock_cb2 off (102 pieces refused and 106 closed under 1B, 0 and 112
under 1A): the boards whose own rule file names a class width above the board minimum on nets that carry thinner
tracks.

## Controls

- The generator changed the project file on 9 of 9 boards; its 9 files are byte-equal to step 2's.
- The builder's rule on this tool's piece list gives the builder's thin_pieces_1B and thin_pieces_1A on 18 of 18
  rows; detail.required equals the builder's total on 18 of 18.
- The tool's W and N counts equal detail.error_types of the scorer's row in 108 of 108 calls.
- The placed boards carry 0 tracks, so no piece is exempt as "came with the input".
- Forms in, t and i read the same W and closed under 1B on 18 of 18 rows (the chain behind the cause classes).
- Pruning: at most 16 rounds a call (cap 200).
- DRC hygiene: KiCad's report hit its cap of 199 for the type silk_over_copper on 3 boards (avr_frs_shield,
  clock_cb2, phone_rtty_interface; 36 of 108 calls); that type's count there is a lower bound. No other type was
  capped. W and N are the scorer's own checks and have no cap.

## Not checked

- Letter 1A as a released tree: the constant was set by assignment in the worker, not by the 1A patch tree.
- No route was made from form ii's rule file, so nothing here forecasts a hidden run under default C.
- One route a side: no spread. T1, T3 and T5 of the 108 rows are stored (step4/out/) and were not read into the
  report.
- The hidden-test scripts were read, never run.
- pcb-kjca was not started.

## Files

runs/referee/pcb-n0h7/step4/: stored.py (prepare, run, table, report), verify.py, table.tsv, table.md,
summary.json, rulefile.tsv, prepare.json, gen/ (the generator's files), forms/ (the scorer's inputs), out/ (108
scorer rows with the full lists of refused pieces).
