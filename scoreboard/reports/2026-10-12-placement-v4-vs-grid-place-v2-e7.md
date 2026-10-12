# placement-v4 against the grid bar on place-v2 under e7: line_gain (the placement line's first verdict on this suite)

Task pcb-jy5i step 4, 2026-10-12. A verdict from stored rows: nothing was routed, no placer ran, no eval/ file was touched.
Scorer p1 beside evaluator e7; suite place-v2 (35 boards, all real; suite file sha256 de7d9abe...; release commit 9bf28c5); inner router fr-keepout v21 (f5d8428, 300 s, seed 0) on both sides.
No promotion follows from this report: scoreboard/champions.json and scoreboard/evaluated.txt stay as they are.

## RULES (written and hashed before the tool read any placement-v4 row)

The definitions are those of the place-v1 verdict (scoreboard/reports/2026-10-11-placement-v4-vs-grid-place-v1-e7.md;
gain_place_p1.gain(), t2(), clean() and fails() are loaded unchanged). The suite, the bar file, the noise file and the
run ids change. One reading differs from the place-v1 text and is marked NEW READING (the guard's T0 and T1 part).

What I knew when I wrote this section, so that the reader can judge how blind it was:
- from the 3 published run reports (steps 1 to 3): in each run P0 35 of 35 and T0 failures 0; mean T2 .917742, .917593,
  .918641; clean 16, 15, 14; shorts on one board (NavigationThing) in each run;
- from the published bar: mean T2 .598462, 10 boards without a grid placement, and shorts on the grid's side on 3 boards
  in 3 of 3 runs (NavigationThing, VariableGainAmplifier, avr_frs_shield);
- by an unintended print while I looked up the layout of the run-3 report (11:25): that report's lines of 5 boards
  (DasBlinkinput, ESP07-Breakout, FlashProgrammer, LED_port-status, LiPoSensor: T2, T3, clean);
- so I knew that rule 1 would hold by a wide margin, and that the two readings of the guard's T1 part below give
  different words. No board of placement-v4 had been compared with the bar.

Inputs:
- bar: scoreboard/baselines/grid-e7-place-v2.json (grid packing + the pin; pcb-o1sv). Its 3 runs:
  runs/eval/grid-place-v2-e7-aa1, -aa2b, -aa3b.
- floor and spreads: scoreboard/noise/e7-place-v2.json (groups.real.noise_floor = floors.champion_grid;
  boards.<id>.T2_spread, the grid's).
- candidate: placement-v4 (router/candidates/placement.json at c28ee7c). Its 3 runs:
  runs/eval/placement-v4-place-v2-e7-r1, -r2, -r3, with the run reports
  scoreboard/reports/2026-10-12-placement-v4-place-v2-e7-run1.json, -run2, -run3.

Stop conditions (checked before any comparison; a stop writes no report):
- this head is not the text whose sha256 was recorded (runs/referee/placement-v4-place-v2/verdict_rules.json);
- the suite file is not sha256 de7d9abe... with 35 ids, or the bar or the noise file names another suite, release or scorer;
- a rows file without 35 rows or with ids that are not the suite's; a row or a run key whose scorer is not p1, whose
  evaluator is not e7 or whose inner router is not f5d8428; a placement-v4 run that is not the placer at c28ee7c;
- a grid rows file whose sha256 is not the one published with the bar; a bar value that is not the mean of the grid's 3
  stored rows; the bar's P0 differing between its runs; the floor differing between the bar file and the noise file;
- a placement-v4 run whose run report does not say "complete run for the verdict" with 0 failed checks, whose P0 count,
  mean T2 or clean count is not the rows', or whose rows differ from the lines published in that report (P0, T0, T1, T2,
  T3, clean per board);
- a wave of a placement-v4 run that is marked LOADED, or that counts neither by the release tree (eval/ equal to
  9bf28c5's but for RELEASES) nor by the tree rule (scoreboard/tools/place_v2_tree_rule.py);
- a board whose placed board (sha256) in run 3 is not run 1's (the ruling under which run 3 counts from the main tree).

Values:
- All 35 place-v2 boards are real boards. Per board, the bar is the bar file's T2 as published; the candidate's T2 is
  the mean of its 3 stored runs. A row that fails P0 has T2 = 0 (the suite's P0 rule). Clean on a side = clean in 3 of 3
  runs.

Guard:
- P0 (program.md: "A version that fails P0 on any board is never a gain"): a P0 failure on any of the 105 placement-v4
  rows = line_gain no; the report names the board and the check that failed.
- T0 and T1, NEW READING. program.md: "A new T0 or T1 failure is never a gain." The place-v1 text and
  gain_place_p1.fails() read ANY T0 or T1 failure on a placement-v4 row as the guard failing; on place-v1 the two never
  differed (0 of 102 rows had one). On place-v2 they differ, and I knew it when I wrote this (see above). The word is
  formed with program.md's wording, read as the Referee's dev-suite verdicts read it (scoreboard/tools/verdict_rerun.py,
  fr250_e5.py: a failure is new when the bar side has none on that board) and taken strictly for a 3-run bar: a T0 or
  T1 failure on a placement-v4 row is NEW unless the grid fails the same tier on that board in every one of its 3 runs
  (a board without a grid placement fails T0 in that run and has no T1). A new failure in any run = line_gain no. A
  failure that is not new does not decide; it is reported with the count of shorts on both sides by run.
- The word under the place-v1 tool's guard (any T0 or T1 row) is reported beside the verdict. Where the two words
  differ, a line FOR THE LEAD TO OVERRULE says so. The bead orders "definitions unchanged (...the P0 guard)" and
  "line_gain by program.md's Gain rules": this reading keeps the P0 guard and takes the T0 and T1 part from program.md
  as written.

Gain rule 1: the mean T2 rises by at least max(floor, min(.01, (1 - bar mean) / 4)). The verdict uses all rows. The
floor is the champion's (floors.champion_grid = .005; the lead's ruling, PLAN c20261012-053748).
- Also reported, not part of the verdict: the rise without the rows the noise file marks for load (per board, each
  side's mean over its runs that are not marked on that board), and the rise over the boards with no marked row.

Gain rule 2: the boards clean on placement-v4 (3 of 3) and not clean on the grid in any run are counted and named; so
are the boards clean on the grid in any run and not clean on placement-v4 in 3 of 3. The rule holds with 2 or more of
the first and none of the second. The 3 stored runs per side stand for the rule's re-run: no new run.

Gain rule 3: the boards that rise by .10 or more are named (rise = candidate mean - bar value), and the boards that
fall by more than max(.03, 3 x the board's spread in the noise file; the spread is the champion pipeline's, the
grid's). The rule holds with at least one board up and no board beyond its fall bound. A fall beyond the bound = it is
reported and there is NO verdict (the rule's re-run would be a routing run: the lead orders it).
- Also reported, not part of the verdict: how many of the boards that rise do so in each of the 3 runs taken alone.

line_gain = yes if the guard holds and any one rule holds; the report says which rules hold; "vs" names the grid bar.

Floors: the word is formed with the champion's floor. Beside it the report gives placement-v4's own floor from its 3
runs by the noise tool's arithmetic (noise_place_p1.table, noise_e5.group_stats: SE of a difference of two single-run
mean T2s over the 35 boards; floor = max(2.5 x SE, .005)) and writes it to the noise file as floors.line_best with the
ratio of the two floors and a line_best block. A line FOR THE LEAD if the ratio is above 2 or if any gain rule's yes or
no differs under the larger of the two floors.

Also reported, not part of the verdict: each rule's numbers over the 25 boards the grid places legally in every run
(the bar holds 10 boards without a grid placement, T2 = 0); P0 count, mean T2 and clean count per run and over the 3;
placement-v4's noisy boards (T2 spread above 0 or a clean flip) and the largest spread; per board T2 and clean beside
the bar; the boards open (T2 below 1) in every run with their open connections by run (tiers.detail.unconnected_legal
of required); the load readings of the 3 runs; the trees of the 3 runs.

Not in this task: the hidden test, any change of scoreboard/champions.json or scoreboard/evaluated.txt, a promotion,
a gate decision.

<!-- results below: written by scoreboard/tools/gain_place_v2_e7.py; everything above this line was written first -->

## Result

line_gain: yes; rule: rule 1 and rule 2 and rule 3 (rule 1: mean T2 +0.319530 against 0.010000; rule 2: 11 boards newly clean, 0 lost; rule 3: 17 boards up by .10 or more, 0 beyond the fall bound); vs: grid packing + the pin (bar scoreboard/baselines/grid-e7-place-v2.json, p1 beside e7, place-v2)

Under the place-v1 tool's guard (any T0 or T1 failure on a placement-v4 row): no (guard: a P0, T0 or T1 failure on a candidate row).

FOR THE LEAD TO OVERRULE: the two readings of the guard give different words. Under the place-v1 tool's guard (any T0 or T1 failure on a placement-v4 row) the word is NO (guard: a P0, T0 or T1 failure on a candidate row); under program.md's wording ('a new T0 or T1 failure'), which forms this report's word, it is YES. I knew of the difference before the rules were hashed (RULES, 'What I knew').

hidden_test: not asked (no promotion and no gate in this task). scoreboard/champions.json and scoreboard/evaluated.txt: unchanged.

Checks before the comparison (no stop condition met): 6 runs of 35 rows; the grid's rows files the published ones (sha256); scorer p1, evaluator e7 and inner router f5d8428 on every row and in every run's key; the bar equal to the mean of the grid's stored rows; each placement-v4 run report complete with 0 failed checks and equal to its rows; no LOADED wave and every wave counting by a tree check; run 3's placed boards equal to run 1's; this head the text hashed at 2026-10-12 11:31:04 (sha256 2efcfd5b1777...).

Guard (program.md's wording): holds. Of 105 placement-v4 rows: P0 failures 0, new T0 failures 0, new T1 failures 0; T0 or T1 failures that are not new (the grid fails the same tier on that board in 3 of 3 runs): 3 rows.
- P0 failures: none
- new T0 or T1 failures: none
- not new: NavigationThing_NavigationThing (T1): shorts on placement-v4 by run {"1": 1, "2": 1, "3": 1}, on the grid by run [3, 3, 3]

Rule 1 HOLDS: mean T2 0.598462 -> 0.917992, rise +0.319530 against a threshold of 0.010000 (floor 0.005). Without marked rows: +0.319530 (35 boards; 35 boards have no marked row).

Rule 2 HOLDS: 11 boards clean on placement-v4 in 3 of 3 and on the grid in no run; 0 clean on the grid in a run and not on placement-v4 in 3 of 3. Clean counts: placement-v4 14 (3 of 3), the grid 2 (3 of 3; 3 in any run).
- newly clean: ESP07-Breakout_ESP07-Breakout, NRC2016_z80, NiMH-Charger_NiMH_Charger, PCB_small_halogen_replacement, Photodiode_dethead, S4A-Mini-board_s4a-mini-board, avr_frs_shield_avr_frs, filament_extruder_extruder, iCE40-IO_ICE40-IO_Rev_A, phone_rtty_interface_phone_rtty_rev_b, wavegen_wavegen-alt
- lost: none
- clean on placement-v4 in some runs only: Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M, bee-light-measurement-matrix_bee-light-measurement-matrix

Rule 3 HOLDS: 17 boards up by .10 or more (17 of them in each of the 3 runs taken alone); 0 beyond the fall bound.
- up: DasBlinkinput_Das_Blinkinput, ESP07-Breakout_ESP07-Breakout, FlashProgrammer_flash_programmer, LED_port-status_LED_port-status, LiPoSensor_lipo_sensor, Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M, NRC2016_z80, NavigationThing_NavigationThing, OpenHardwareExG_Shield_OpenHardwareExG_Shield, TMC261-stepstick_TMC261-stepstick-v1.1, ThinkerShield_ThinkerShield, VariableGainAmplifier_AnalogFrontEnd, WeatherSpot_Weather_station_unit, bobc_matrix_clock, clock_cb2, filament_extruder_extruder, phone_rtty_interface_phone_rtty_rev_b
- beyond the fall bound (board, fall, bound): none
- falls inside the bound (board, fall, bound): [["kitspace_Driverino-Shield", 0.026315, 0.030387], ["newer-motor-controllers_stm32f407riser", 0.019323, 0.03]]

Boards up / down / same: 29 / 2 / 4.

## Floors

The word is formed with the champion's floor 0.005 (the grid's SE of a difference of two mean T2s: 0.001753). placement-v4's own floor from its 3 runs: SE 0.001814 (from the run means: 0.000802), floor 0.005; ratio of the two floors 1.0. Gain rules whose yes or no differs under the larger floor: none. Written to scoreboard/noise/e7-place-v2.json (floors.line_best, floors.ratio, line_best).

## The 3 runs of placement-v4

| run | P0 pass | T0 failures | mean T2 | clean | boards with shorts |
|---|---|---|---|---|---|
| placement-v4-place-v2-e7-r1 | 35 of 35 | 0 | 0.917742 | 16 | NavigationThing_NavigationThing |
| placement-v4-place-v2-e7-r2 | 35 of 35 | 0 | 0.917593 | 15 | NavigationThing_NavigationThing |
| placement-v4-place-v2-e7-r3 | 35 of 35 | 0 | 0.918641 | 14 | NavigationThing_NavigationThing |

Over the 3: mean T2 0.917992; clean in 3 of 3 runs on 14 boards, in any run on 16.

Noisy boards of placement-v4 (T2 spread above 0 or a clean flip): 12 of 35; largest spread 0.027523; clean flips on: Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M, bee-light-measurement-matrix_bee-light-measurement-matrix.

| board | run 1 | run 2 | run 3 | spread | clean by run |
|---|---|---|---|---|---|
| VariableGainAmplifier_AnalogFrontEnd | 0.8739 | 0.9279 | 0.8919 | 0.027523 | nnn |
| kitspace_120-channel-test-board | 0.4900 | 0.4498 | 0.4819 | 0.021251 | nnn |
| ThinkerShield_ThinkerShield | 0.9600 | 0.9600 | 0.9867 | 0.015396 | nnn |
| rgb-strip-controller__autosave-rgb-strip | 0.7179 | 0.7179 | 0.7436 | 0.014804 | nnn |
| Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M | 1.0000 | 1.0000 | 0.9851 | 0.008617 | yyn |
| FlashProgrammer_flash_programmer | 0.9574 | 0.9433 | 0.9433 | 0.008189 | nnn |
| LiPoSensor_lipo_sensor | 0.9028 | 0.8889 | 0.8889 | 0.008019 | nnn |
| TMC261-stepstick_TMC261-stepstick-v1.1 | 0.7479 | 0.7603 | 0.7603 | 0.007157 | nnn |
| bobc_matrix_clock | 0.6216 | 0.6216 | 0.6108 | 0.006242 | nnn |
| kitspace_Driverino-Shield | 0.9298 | 0.9298 | 0.9386 | 0.005064 | nnn |
| OpenHardwareExG_Shield_OpenHardwareExG_Shield | 0.9084 | 0.9110 | 0.9162 | 0.003999 | nnn |
| bee-light-measurement-matrix_bee-light-measurement-matrix | 1.0000 | 0.9939 | 0.9939 | 0.003499 | ynn |

Boards open (T2 below 1) in every run: 19. Open connections of required, by run:
- DasBlinkinput_Das_Blinkinput: 2 of 72, 2 of 72, 2 of 72
- FlashProgrammer_flash_programmer: 6 of 141, 8 of 141, 8 of 141
- LED_port-status_LED_port-status: 16 of 40, 16 of 40, 16 of 40
- LiPoSensor_lipo_sensor: 7 of 72, 8 of 72, 8 of 72
- NavigationThing_NavigationThing: 4 of 90, 4 of 90, 4 of 90
- OpenHardwareExG_Shield_OpenHardwareExG_Shield: 35 of 382, 34 of 382, 32 of 382
- TMC261-stepstick_TMC261-stepstick-v1.1: 61 of 242, 58 of 242, 58 of 242
- ThinkerShield_ThinkerShield: 3 of 75, 3 of 75, 1 of 75
- VariableGainAmplifier_AnalogFrontEnd: 14 of 111, 8 of 111, 12 of 111
- WeatherSpot_Weather_station_unit: 7 of 94, 7 of 94, 7 of 94
- bobc_matrix_clock: 70 of 185, 70 of 185, 72 of 185
- clock_cb2: 1 of 113, 1 of 113, 1 of 113
- fan_controller_fan_controller: 1 of 115, 1 of 115, 1 of 115
- kitspace_120-channel-test-board: 127 of 249, 137 of 249, 129 of 249
- kitspace_Driverino-Shield: 8 of 114, 8 of 114, 7 of 114
- kitspace_USB-C-Screen-Adapter-LDR6023SS: 7 of 134, 7 of 134, 7 of 134
- newer-motor-controllers_stm32f407riser: 49 of 138, 49 of 138, 49 of 138
- rgb-strip-controller__autosave-rgb-strip: 11 of 39, 11 of 39, 10 of 39
- shutter_Shutter_V4: 1 of 58, 1 of 58, 1 of 58

Load (a wave starts only at a 1-minute load under 6; LOADED = a 1-minute load above 20 in the post reading, in a runs/state/load.tsv sample inside the wave, or in a sample within 60 s after its end):
- placement-v4-place-v2-e7-r1: 1-minute load before the waves [0.6, 2.93], after them [1.15, 3.01]; load-file samples [2.87, 1.38, 2.28, 2.33]; LOADED waves none; holds 0
- placement-v4-place-v2-e7-r2: 1-minute load before the waves [1.03, 2.89], after them [1.12, 3.15]; load-file samples [2.36, 2.54, 1.41, 2.29]; LOADED waves none; holds 0
- placement-v4-place-v2-e7-r3: 1-minute load before the waves [0.25, 3.2], after them [1.24, 4.02]; load-file samples [2.05, 1.27, 2.43, 3.17]; LOADED waves none; holds 0

The 3 runs were scored in different trees (run 1: a4ed702, counts by the release tree; run 2: 1d95582, counts by the release tree; run 3: 0cfccf2, counts by the tree rule (place_v2_tree_rule.py)). The trees differ in h2's three eval/ files (eval/PROTOCOL.md, eval/holdout_place.py, eval/tests/test_holdout_place.py) and, for run 3, in the main tree's router/; a run executes neither (the placer runs from the git archive of c28ee7c, the inner router from the pin's archive tree, and no eval/ module imports router/). The placed boards of the 3 runs are equal on 35 of 35 boards (sha256).

## Not part of the verdict

Over the 25 boards the grid places legally in every run (the other 10 are the bar's P0 failures, T2 = 0): mean T2 0.837846 -> 0.910091, rise +0.072245 against 0.010000 (rule 1 holds); 7 newly clean, 0 lost (rule 2 holds); 7 up by .10 or more, 0 beyond the fall bound (rule 3 holds); up / down / same 19 / 2 / 4.

## Per board

| board | bar T2 | placement-v4 T2 | diff | v4 T2 by run | grid clean runs | v4 clean runs |
|---|---|---|---|---|---|---|
| DasBlinkinput_Das_Blinkinput | 0.000000 | 0.972222 | +0.972222 | 0.9722, 0.9722, 0.9722 | 0 | 0 |
| ESP07-Breakout_ESP07-Breakout | 0.000000 | 1.000000 | +1.000000 | 1.0000, 1.0000, 1.0000 | 0 | 3 |
| FlashProgrammer_flash_programmer | 0.768322 | 0.947991 | +0.179669 | 0.9574, 0.9433, 0.9433 | 0 | 0 |
| LED_port-status_LED_port-status | 0.000000 | 0.600000 | +0.600000 | 0.6000, 0.6000, 0.6000 | 0 | 0 |
| LiPoSensor_lipo_sensor | 0.000000 | 0.893519 | +0.893519 | 0.9028, 0.8889, 0.8889 | 0 | 0 |
| Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M | 0.000000 | 0.995025 | +0.995025 | 1.0000, 1.0000, 0.9851 | 0 | 2 |
| NRC2016_z80 | 0.000000 | 1.000000 | +1.000000 | 1.0000, 1.0000, 1.0000 | 0 | 3 |
| NavigationThing_NavigationThing | 0.792593 | 0.955556 | +0.162963 | 0.9556, 0.9556, 0.9556 | 0 | 0 |
| NiMH-Charger_NiMH_Charger | 0.918519 | 1.000000 | +0.081481 | 1.0000, 1.0000, 1.0000 | 0 | 3 |
| OpenHardwareExG_Shield_OpenHardwareExG_Shield | 0.614311 | 0.911867 | +0.297556 | 0.9084, 0.9110, 0.9162 | 0 | 0 |
| PCB_small_halogen_replacement | 0.980769 | 1.000000 | +0.019231 | 1.0000, 1.0000, 1.0000 | 0 | 3 |
| Photodiode_dethead | 1.000000 | 1.000000 | +0.000000 | 1.0000, 1.0000, 1.0000 | 0 | 3 |
| Prototyping_Workshop_Prototyping_PCB | 1.000000 | 1.000000 | +0.000000 | 1.0000, 1.0000, 1.0000 | 3 | 3 |
| S4A-Mini-board_s4a-mini-board | 0.980769 | 1.000000 | +0.019231 | 1.0000, 1.0000, 1.0000 | 0 | 3 |
| TMC261-stepstick_TMC261-stepstick-v1.1 | 0.644628 | 0.756198 | +0.111570 | 0.7479, 0.7603, 0.7603 | 0 | 0 |
| ThinkerShield_ThinkerShield | 0.742222 | 0.968889 | +0.226667 | 0.9600, 0.9600, 0.9867 | 0 | 0 |
| VariableGainAmplifier_AnalogFrontEnd | 0.693694 | 0.897898 | +0.204204 | 0.8739, 0.9279, 0.8919 | 0 | 0 |
| WeatherSpot_Weather_station_unit | 0.000000 | 0.925532 | +0.925532 | 0.9255, 0.9255, 0.9255 | 0 | 0 |
| avr_frs_shield_avr_frs | 1.000000 | 1.000000 | +0.000000 | 1.0000, 1.0000, 1.0000 | 0 | 3 |
| bee-light-measurement-matrix_bee-light-measurement-matrix | 0.945455 | 0.995960 | +0.050505 | 1.0000, 0.9939, 0.9939 | 0 | 1 |
| bobc_matrix_clock | 0.410811 | 0.618018 | +0.207207 | 0.6216, 0.6216, 0.6108 | 0 | 0 |
| bypass_crossmix_bypass_crossmix | 0.994536 | 1.000000 | +0.005464 | 1.0000, 1.0000, 1.0000 | 1 | 3 |
| clock_cb2 | 0.000000 | 0.991150 | +0.991150 | 0.9911, 0.9911, 0.9911 | 0 | 0 |
| fan_controller_fan_controller | 0.991304 | 0.991304 | +0.000000 | 0.9913, 0.9913, 0.9913 | 0 | 0 |
| filament_extruder_extruder | 0.000000 | 1.000000 | +1.000000 | 1.0000, 1.0000, 1.0000 | 0 | 3 |
| iCE40-IO_ICE40-IO_Rev_A | 0.907407 | 1.000000 | +0.092593 | 1.0000, 1.0000, 1.0000 | 0 | 3 |
| kitspace_120-channel-test-board | 0.427041 | 0.473896 | +0.046855 | 0.4900, 0.4498, 0.4819 | 0 | 0 |
| kitspace_Driverino-Shield | 0.959064 | 0.932749 | -0.026315 | 0.9298, 0.9298, 0.9386 | 0 | 0 |
| kitspace_Potentiometer_mount_16LED | 1.000000 | 1.000000 | +0.000000 | 1.0000, 1.0000, 1.0000 | 3 | 3 |
| kitspace_USB-C-Screen-Adapter-LDR6023SS | 0.917910 | 0.947761 | +0.029851 | 0.9478, 0.9478, 0.9478 | 0 | 0 |
| newer-motor-controllers_stm32f407riser | 0.664251 | 0.644928 | -0.019323 | 0.6449, 0.6449, 0.6449 | 0 | 0 |
| phone_rtty_interface_phone_rtty_rev_b | 0.000000 | 1.000000 | +1.000000 | 1.0000, 1.0000, 1.0000 | 0 | 3 |
| rgb-strip-controller__autosave-rgb-strip | 0.675214 | 0.726496 | +0.051282 | 0.7179, 0.7179, 0.7436 | 0 | 0 |
| shutter_Shutter_V4 | 0.931034 | 0.982759 | +0.051725 | 0.9828, 0.9828, 0.9828 | 0 | 0 |
| wavegen_wavegen-alt | 0.986301 | 1.000000 | +0.013699 | 1.0000, 1.0000, 1.0000 | 0 | 3 |

Generated by scoreboard/tools/gain_place_v2_e7.py (the arithmetic of gain_place_p1.gain(), unchanged) from the stored rows; numbers in the .json beside this file.
