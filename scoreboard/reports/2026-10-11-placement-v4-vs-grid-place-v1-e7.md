# placement-v4 against the grid bar on place-v1 under e7: line_gain (gate 3, Gain part only)

Task pcb-cead (release e7 step 3, part B), 2026-10-11. Stored boards scored again under e7: nothing was routed, no placer ran, no scorer file was touched.
Scorer p1 beside evaluator e7; suite place-v1 (34 boards, sha 90f48f35...); inner router fr-keepout v21 (f5d8428, 300 s, seed 0) on both sides.

Under e7 the rules below are the p1 report's, copied byte for byte (section RULES, from scoreboard/reports/2026-10-11-placement-v4-vs-grid-place-v1-p1.md).
They are read with these substitutions only, fixed here before any e7 row of place-v1 was read (pcb-cead, R1 and R3):
- "scoreboard/baselines/grid-p1-place-v1.json" = scoreboard/baselines/grid-e7-place-v1.json (the grid's 3 runs under e7);
- "scoreboard/noise/p1-place-v1.json" = scoreboard/noise/e7-place-v1.json (floor and per-board spread under e7);
- each run "runs/eval/<id>" = its e7 run "runs/eval/<id>-e7": the same placed and routed boards with the tier vector
  eval.metrics.tiers() gives under e7 (scored again in pcb-iy84; nothing routed or placed again: letter A of the
  pad-model request); a row with no routed board stays the suite's P0 row (T2 = 0);
- "the sha256 published with the bar or the noise file" = the e7 run's rows file as published in the two e7 files;
- "evaluator e6" = evaluator e7 (release commit fdd5eef); the placement scorer stays p1 (c7abc45).
Which runs count, the pairing, the means, the guard, the three Gain rules and their thresholds are unchanged.
The hidden test is not asked in this task (pcb-cead names it "not in this bead"); scoreboard/champions.json gets no
place-v1 entry here.

## RULES (written before any row was compared; from the bead, with my readings marked "reading")

Inputs, all published by pcb-cld:
- bar: scoreboard/baselines/grid-p1-place-v1.json (grid packing + the pin). Its 3 runs: runs/eval/grid-place-v1-p1-aa1,
  -aa2, -aa3.
- floor and spreads: scoreboard/noise/p1-place-v1.json (groups.real.noise_floor; boards.<id>.T2_spread).
- candidate: placement-v4 (c28ee7c). Its 3 runs: runs/eval/placement-v4-place-v1-p1, -aa2, -aa3.

Stop conditions (checked before any comparison; a stop writes no report): a rows file without 34 rows or with ids that
are not the suite's; a row whose scorer is not p1 or whose inner router is not f5d8428; a rows file whose sha256 is not
the one published with the bar or the noise file; a bar value that is not the mean of the grid's 3 stored rows.

Values:
- All 34 place-v1 boards are real boards. Per board, the bar is the bar file's T2 as published; the candidate's T2 is
  the mean of its 3 stored runs. A row that fails P0 has T2 = 0 (the suite's P0 rule). Clean on a side = clean in 3 of 3
  runs.

Guard: a P0, T0 or T1 failure on any of the 102 placement-v4 rows = line_gain no (program.md: never a gain).

Gain rule 1: the mean T2 rises by at least max(floor, min(.01, (1 - bar mean) / 4)). The verdict uses all rows.
- Also reported, not part of the verdict: the rise without the rows the noise report marks for load. Reading: per
  board, each side's mean over its runs that are not marked on that board (all 34 boards stay); and, as a second
  number, the rise over the boards with no marked row on either side.

Gain rule 2: the boards clean on placement-v4 (3 of 3) and not clean on the grid in any run are counted and named; so
are the boards clean on the grid in any run and not clean on placement-v4 in 3 of 3. The rule holds with 2 or more of
the first and none of the second. The 3 stored runs per side stand for the rule's re-run: no new run.

Gain rule 3: the boards that rise by .10 or more are named (rise = candidate mean - bar value), and the boards that
fall by more than max(.03, 3 x the board's spread in the noise file). Reading: the spread is the champion pipeline's
(the grid's: boards.<id>.T2_spread), as in the joint-search-v2 report. The rule holds with at least one board up and no
board beyond its fall bound. A fall beyond the bound = it is reported and there is NO verdict (the rule's re-run would
be a routing run: the lead orders it).
- Also reported, not part of the verdict: how many of the boards that rise do so in each of the 3 runs taken alone.

line_gain = yes if the guard holds and any one rule holds; the report says which rules hold.

Also reported, not part of the verdict (the bar holds 8 boards on which the grid finds no legal placement, T2 = 0): each
rule's numbers over the 26 boards the grid places legally in every run, so that the reader can see how much of the
result is "the grid does not fit" and how much is routing on a legal placement.

Not in this task: the hidden test (p1 has no hidden-test path), any change of scoreboard/champions.json, gate 3's
decision.

<!-- results below: written by scoreboard/tools/gain_place_e7.py; everything above this line was written first -->

## Result

line_gain: yes; rule: rule 1 and rule 3 (rule 1: mean T2 +0.272247 against 0.010000; rule 2: 12 boards newly clean, 1 lost; rule 3: 11 boards up by .10 or more, 0 beyond the fall bound); vs: grid packing + the pin (bar scoreboard/baselines/grid-e7-place-v1.json, p1 beside e7, place-v1)

hidden_test: {"decision": "gate3-placement-v4", "need": "better", "answer": "yes"}

Hidden test (added by pcb-z8hh; the rows and the line_gain of this report are pcb-cead's, unchanged): answered yes to 'better' (program.md lines 152-154) on 2026-10-11, read at 18:43. Run gate3-placement-v4-20261011-174956, launched 17:49:56 on the 209 hidden boards; the tool prints no end time (it read running at 18:09:40, so the run ended between 18:09:40 and 18:43:45). Candidate placement-v4 (router/candidates/placement.json@c28ee7c) against grid packing, each followed by the pinned inner router (fr-keepout v21, f5d8428). Releases: e7 (evaluator), p1 (placement scorer) and h1 (the hidden-test path for placement versions, eval/holdout_place.py), release commit fdd5eef; run from the tree at 302c071, whose eval/ is the release commit's plus the RELEASES lines of 3f98bc8. The month's count after it: 2 of 4 runs. Boards in the verdict: 18. That is what the path's screen and keep rule left of the 209 (the release request estimated about 9 from the dev pool's share, 34 of 779; program.md line 142 expected about 40); nothing else was read from the run, and per-board results stay private. Remark, not a result: by program.md line 139 a board without a legal placement counts as T2 = 0 on either side, and on place-v1 the grid has none on 8 of 34 boards; how much of this yes is 'the grid does not fit' on the hidden boards is not known to anyone.

gate3: both parts answered yes (Gain: this report's line_gain; hidden test: hidden_test); gate 3 itself is applied by the lead's PLAN, not decided here. scoreboard/champions.json: unchanged.

Checks before the comparison: 6 runs of 34 rows, every rows file the published one (sha256), scorer p1 and inner router f5d8428 on every row and in every run's key, the bar equal to the mean of the grid's stored rows. No stop condition met.

Guard: holds (0 of 102 placement-v4 rows with a P0, T0 or T1 failure).

Rule 1 HOLDS: mean T2 0.722373 -> 0.994620, rise +0.272247 against a threshold of 0.010000 (floor 0.005). Without the marked rows: +0.272147 (34 boards); over the 22 boards with no marked row on either side: +0.359321.

Rule 2 does not hold: 12 boards clean on placement-v4 in 3 of 3 and on the grid in no run; 1 clean on the grid in a run and not on placement-v4 in 3 of 3. Clean counts: placement-v4 19 (3 of 3), the grid 8 (3 of 3; 8 in any run).
- newly clean: AVR-ISP_level-shifter_AVR-ISP_level-shifter, Amiga-A1012-PCB_Amiga-A1012, Arduino_Lipo_Storage_Discharger_Lipo_Storage_Discharger, AzizLight_AzizLight, Biscay_Blueeye_sipm-comp, SynthDrumTrigger_Synth_Drum_Trigger, boards_shift-register-demo-v2, boatcontrol_NonLatchingNO30A, kitspace_led_driver, led_array_atmega8_led_array, one-shift-register_one-shift-register, two-daisy-chained-shift-registers_two-shift-registers
- lost: kitspace_aquarius
  - kitspace_aquarius: T2 by run [1.0, 1.0, 1.0], T3 by run [1, 1, 1] ({"copper_edge_clearance": 1}); the same placement in the 3 runs: yes. Error items on the routed board (run 1): [["copper_edge_clearance", "Board edge clearance violation (board setup constraints edge clearance 0.5000 mm; actual 0.4450 mm)", ["Segment on Edge.Cuts", "Pad 2 [/Inputs/POT00] of RV1 on B.Cu"]]]. Error items on the placed board before routing (run 1): [["copper_edge_clearance", "Board edge clearance violation (board setup constraints edge clearance 0.5000 mm; actual 0.4450 mm)", ["Segment on Edge.Cuts", "Pad 2 [/Inputs/POT00] of RV1 on B.Cu"]]].

Rule 3 HOLDS: 11 boards up by .10 or more (11 of them in each of the 3 runs taken alone); 0 beyond the fall bound.
- up: 74Logic_SA_ADC_SA-ADC, AVR-ISP_level-shifter_AVR-ISP_level-shifter, Arduino_Lipo_Storage_Discharger_Lipo_Storage_Discharger, AzizLight_AzizLight, E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver, SynthDrumTrigger_Synth_Drum_Trigger, boards_shift-register-demo-v2, boatcontrol_NonLatchingNO30A, cat-trainer_teensy_base_pcb, led_array_atmega8_led_array, one-shift-register_one-shift-register
- beyond the fall bound (board, fall, bound): none
- falls inside the bound (board, fall, bound): none

Boards up / down / same: 22 / 0 / 12.

## Not part of the verdict

Over the 26 boards the grid places legally in every run (the other 8 are the bar's P0 failures, T2 = 0): mean T2 0.944641 -> 0.995261, rise +0.050619 against 0.010000 (rule 1 holds); 6 newly clean, 1 lost (rule 2 does not hold); 3 up by .10 or more, 0 beyond the fall bound (rule 3 holds); up / down / same 14 / 0 / 12.

Load marks (the noise report's rule: a wave whose 1-minute load was above 6 before it started is marked; no run is dropped): grid-place-v1-p1-aa2-e7: 8 boards; placement-v4-place-v1-p1-aa3-e7: 12 boards.

DRC caps and censoring (from the noise file): capped error types in 0 of 6 runs (the capped types are warnings: no clean status depends on them); censored rows in 0 runs; longest router time 263.59 s of 300.

placement-v4 below T2 = 1 in a run (board: its 3 runs): 1-Wire-Wing-pcb_1-Wire_Wing: [0.979167, 0.979167, 0.979167]; 74Logic_SA_ADC_SA-ADC: [0.997768, 0.997768, 0.997768]; RX5808_diversityModule: [0.989796, 0.989796, 1.0]; a123-battery-integration_BCM: [0.993827, 0.993827, 0.993827]; cat-trainer_teensy_base_pcb: [0.940299, 0.940299, 0.940299]; motor-3xdrv8833-hw_ver1: [0.928205, 0.928205, 0.928205]; rgb-led_rgb-led-v2: [0.984615, 0.984615, 0.984615].

## Per board

| board | bar T2 | placement-v4 T2 | diff | grid clean runs | v4 clean runs |
|---|---|---|---|---|---|
| 1-Wire-Wing-pcb_1-Wire_Wing | 0.902778 | 0.979167 | +0.076389 | 0 | 0 |
| 16x12-bits-I2C_I2C_Servo | 0.991071 | 1.000000 | +0.008929 | 0 | 0 |
| 74Logic_SA_ADC_SA-ADC | 0.796875 | 0.997768 | +0.200893 | 0 | 0 |
| APC_AtariPunkConsole | 1.000000 | 1.000000 | +0.000000 | 3 | 3 |
| AVR-ISP_level-shifter_AVR-ISP_level-shifter | 0.000000 | 1.000000 | +1.000000 | 0 | 3 |
| Amiga-A1012-PCB_Amiga-A1012 | 0.941581 | 1.000000 | +0.058419 | 0 | 3 |
| Arduino_Lipo_Storage_Discharger_Lipo_Storage_Discharger | 0.000000 | 1.000000 | +1.000000 | 0 | 3 |
| AzizLight_AzizLight | 0.000000 | 1.000000 | +1.000000 | 0 | 3 |
| Biscay_Blueeye_sipm-comp | 0.909688 | 1.000000 | +0.090312 | 0 | 3 |
| E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver | 0.000000 | 1.000000 | +1.000000 | 0 | 0 |
| HellScribe_HellScribe | 1.000000 | 1.000000 | +0.000000 | 3 | 3 |
| IGN01A_IGN01A | 1.000000 | 1.000000 | +0.000000 | 3 | 3 |
| Open-Source-Power-Supply_PowerSupply_PCB | 1.000000 | 1.000000 | +0.000000 | 0 | 0 |
| PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V | 0.915254 | 1.000000 | +0.084746 | 0 | 0 |
| PWRmeter_PWMeter | 1.000000 | 1.000000 | +0.000000 | 3 | 3 |
| Phased-Array-Microphone-using-FPGA_SateliteMicrophone | 1.000000 | 1.000000 | +0.000000 | 0 | 0 |
| QRPCard_QRPCard | 1.000000 | 1.000000 | +0.000000 | 3 | 3 |
| RX5808_diversityModule | 0.948454 | 0.993197 | +0.044743 | 0 | 0 |
| SynthDrumTrigger_Synth_Drum_Trigger | 0.784314 | 1.000000 | +0.215686 | 0 | 3 |
| Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2 | 1.000000 | 1.000000 | +0.000000 | 0 | 0 |
| WordClock_v2.0_WordClock_v2 | 1.000000 | 1.000000 | +0.000000 | 3 | 3 |
| a123-battery-integration_BCM | 0.987654 | 0.993827 | +0.006173 | 0 | 0 |
| basic_esp_board_basic_esp_board | 1.000000 | 1.000000 | +0.000000 | 0 | 0 |
| boards_shift-register-demo-v2 | 0.000000 | 1.000000 | +1.000000 | 0 | 3 |
| boatcontrol_NonLatchingNO30A | 0.000000 | 1.000000 | +1.000000 | 0 | 3 |
| cat-trainer_teensy_base_pcb | 0.000000 | 0.940299 | +0.940299 | 0 | 0 |
| kitspace_aquarius | 1.000000 | 1.000000 | +0.000000 | 3 | 0 |
| kitspace_led_driver | 0.958333 | 1.000000 | +0.041667 | 0 | 3 |
| led_array_atmega8_led_array | 0.000000 | 1.000000 | +1.000000 | 0 | 3 |
| motor-3xdrv8833-hw_ver1 | 0.923077 | 0.928205 | +0.005128 | 0 | 0 |
| one-shift-register_one-shift-register | 0.646465 | 1.000000 | +0.353535 | 0 | 3 |
| ozinverter_ozinverterkicad | 1.000000 | 1.000000 | +0.000000 | 3 | 3 |
| rgb-led_rgb-led-v2 | 0.938462 | 0.984615 | +0.046153 | 0 | 0 |
| two-daisy-chained-shift-registers_two-shift-registers | 0.916667 | 1.000000 | +0.083333 | 0 | 3 |

Generated by scoreboard/tools/gain_place_e7.py (the arithmetic of gain_place_p1.py, unchanged) from the e7 rows; numbers in the .json beside this file.

## Row source under e7, and the p1 verdict beside it

Rows: the stored p1 runs' placed and routed boards scored again under e7 (pcb-iy84), composed into run folders runs/eval/<stored id>-e7 by scoreboard/tools/compose_place_e7.py; nothing was routed or placed again (letter A of the pad-model request; runs/referee/e7-rescore/PLAN.md lines 34-35). A board with no routed board keeps the suite's P0 row (T2 = 0).

e6 to e7: rows whose tier vector differs from the stored e6 row: 0 of 180 scored again in the 6 runs (boards: none).

Under p1 beside e6 (scoreboard/reports/2026-10-11-placement-v4-vs-grid-place-v1-p1.json): line_gain yes by rule 1 and rule 3; rule 1 rise +0.272247 against 0.010000. Under e7: rule 1 and rule 3; rise +0.272247 against 0.010000. Boards with another value (bar T2, candidate T2 in a run, clean runs on a side): 0.

Checks replaced (bead rule R2):
- summary.json = summarize(rows): the composer writes the summary from the composed rows, so the check cannot fail; in its place the composer compares the e7 summary with the stored run's summary.json and lists the keys that differ (place-composed-record.json: summary_keys_that_differ_from_stored)
- the rows' evaluator label: written by the composer; the witness is each row's table.json row (exit 0, evaluator e7, cap 200, three sha_ok flags), its child tier vector equal to tiers-full.json, and the child's input and routed sha256 equal to the stored row's sha256.placed and sha256.routed
- P0 under e7: not computed again; eval/placement.py and the eval modules it imports are the same blobs at fdd5eef as at c7abc45 (git diff, checked by the composer)
- KiCad DRC JSON (routed_drc.json, p0_drc.json): the routing-time reports of the same board files, reached through the composed folders' links; the re-score kept no DRC JSON (E0 is met for the tier vector only: pcb-37dp)
- the wave recorder's loads, marks and wall times, cpus and jobs: the stored runs' (no routing under e7)
- t1_kinds and t3_kinds of a row: the stored values, kept only where the e7 tier vector leaves T1, detail.shorts and detail.error_types as stored (the composer sets them to null elsewhere and lists the rows)
