# placement-v5 on place-v1 under e7: line_gain against placement-v4 (the placement line's best)

Task pcb-tfe9 step 2, 2026-10-11. Scorer p1 beside evaluator e7 (release commit fdd5eef); suite place-v1 (34 boards, all real).
Candidate: placement@v5 (cd0d4e3: placement-v4's command + --copper-edge), builder step 11 of 27 on the placement line.
Inner router on both sides: fr-keepout v21 (f5d8428, 300 s, seed 0). Nothing is routed or placed in this step: the two runs were made in step 1.

## RULES (written 2026-10-11 13:23, before any tier of a placement-v5 row was read)

Until this section was on disk, only status fields, times and sha256 values of the placement-v5 rows were read (step 1's
recorder and the lead's recount); place_suite's stdout went to files that were still unopened.

Inputs:
- candidate: runs/eval/placement-v5-place-v1-p1/place-v1/rows.jsonl (34 boards) and
  runs/eval/placement-v5-place-v1-p1-rr/place-v1/rows.jsonl: the re-run of the 8 boards whose placement differs from
  placement-v4's (the bead's list, confirmed by sha256 in step 1, fixed before any row was read). It is the rule's one
  re-run of "the boards that changed"; no other re-run is made in this task.
- the line's best: placement-v4's 3 runs composed under e7, runs/eval/placement-v4-place-v1-p1{,-aa2,-aa3}-e7/place-v1/
  rows.jsonl, each the file published in scoreboard/noise/e7-place-v1.json (line_best.runs, sha256).
- floor: scoreboard/noise/e7-place-v1.json, groups.real.noise_floor (place-v1's e7 floor). The file's floor for
  placement-v4 (floors.line_best_placement_v4) must be the same number; a difference is a stop.
- spread per board, for the fall bound: the standard deviation (ddof 1) of placement-v4's 3 values on the board, as
  published in line_best.boards.<id>.T2_spread. Reading: the bar side here is placement-v4, so the spread is the bar
  side's, as it was the grid's when the grid was the bar.

Stop conditions (a stop writes no report): a placement-v4 rows file that is not the published one (sha256) or has not
the suite's 34 ids; a first-run file without the suite's 34 ids; re-run rows that are not the 8 boards of the list; a
row whose scorer is not p1, whose evaluator is not e7 or whose inner router is not f5d8428; a placement-v5 run whose key
is not the placer at cd0d4e3 (and the same command in both runs); a re-run board whose placed sha256 is not its
first-run row's; a published placement-v4 value (T2 by run, spread) that is not what the rows give.

Values (the definitions of gain() in scoreboard/tools/gain_place_p1.py, which gain_place_e7.py runs unchanged; the
function itself is called, with placement-v4 as the bar side):
- Bar per board: the mean T2 of placement-v4's 3 rows. Clean on the bar side is read per run ("in any run", "in no run").
- Candidate value per board: its first-run row; for the 8 re-run boards the mean of their two rows. A row that fails P0
  has T2 = 0. Clean on the candidate = clean in every row the board has.
- Mean T2 = the mean of these values over the 34 boards.

Guard (read first): a P0, T0 or T1 failure, or an error row, on any of the 42 placement-v5 rows = line_gain no
(program.md: a version that fails P0 on any board is never a gain; a new T0 or T1 failure is never a gain).

Gain rule 1: the mean T2 rises by at least max(floor, min(.01, (1 - bar mean) / 4)). The threshold is written as a number.

Gain rule 2: newly clean = clean on placement-v5 in every row and clean on placement-v4 in no run; lost = clean on
placement-v4 in any run and not clean on placement-v5 in every row. The rule holds with 2 or more counted newly clean
boards and no lost board. Reading of "the re-run confirms it": a newly clean board counts only if it is one of the 8
re-run boards (two rows, both clean). A single-row board has placement-v4's placement byte for byte, so a newly clean
reading on it is one more route of the same placement and has no re-run: it is named and not counted. A lost board
counts whatever its number of rows.

Gain rule 3: up = the board's value is .10 or more above its bar value; it counts only on a re-run board, and the report
says whether each of its two rows alone is up by .10. Fall bound per board = max(.03, 3 x spread). A re-run board whose
value falls by more than its bound: its re-run is already in the value, so rule 3 does not hold (rules 1 and 2 are still
read; program.md puts the fall clause in rule 3). A single-row board that falls by more than its bound: reported, and
there is NO verdict ("not decided": the rule's re-run would be a routing run, the lead orders it), as in the
placement-v4 report. The rule holds with at least one counted board up and no board beyond its bound.

line_gain: no if the guard fails; "not decided" in the one case named under rule 3; yes if any one rule holds (the
rules that hold are named); otherwise no ("no gain rule holds"). vs = placement-v4 (the line's best; per board the mean
of its 3 composed e7 runs).

Also reported, not part of the verdict:
- P0 count, mean T2 (the 34 values; the first run alone, checked against its summary.json), clean count, boards up /
  down / same against placement-v4's mean;
- the 8 re-run boards beside placement-v4's 3 rows (T2, T3, clean, T3 by type), the 6 without an edge item one by one;
- on kitspace_aquarius and a123-battery-integration_BCM: the copper_edge_clearance items on the placed board
  (p0_drc.json) and on the routed board (routed_drc.json) and the open connections (unconnected items of
  routed_drc.json), placement-v5's two rows beside placement-v4's run 1;
- the 26 single-row boards: where the row differs from placement-v4's 3 rows (the router's own difference on one
  placement);
- the 1-minute load before each routing call, at the launch and at the end, and the calls marked for load (above 6
  before the call);
- DRC types at kicad-cli's cap and their severity.

Not in this task: the hidden test (the bead: the PLAN that reads this verdict writes its launch; not started here),
scoreboard/champions.json (no promote decision is asked; place-v1 has no champions entry), gate 3's decision.

<!-- results below: written by scoreboard/tools/gain_placement_v5_e7.py; everything above this line was written first -->
## Result

line_gain: no; rule: no gain rule holds (rule 1: mean T2 -0.000677 against 0.005000; rule 2: 1 boards newly clean in both rows, 2 lost; rule 3: 0 boards up by .10 or more, 0 beyond the fall bound); vs: placement-v4 (the placement line's best: per board the mean of its 3 composed e7 runs; p1 beside e7, place-v1)

hidden_test: not asked in this task (pcb-tfe9: the PLAN that reads this verdict writes its launch). scoreboard/champions.json: unchanged. gate 3: not decided here.

Checks before the comparison (no stop condition met): placement-v4's 3 rows files are the published ones (sha256) and give the published values; placement-v5 has 34 + 8 rows, the 8 are the list's and the boards placed differently from placement-v4 are exactly these 8; every row is labelled p1, e7 and f5d8428; both runs' keys name the placer at cd0d4e3 with the registered command; a re-run board's placement equals its first-run row's; the head of this file hashes to the value recorded before the rows were read.

Counts: P0 ok 34 of 34 (re-run 8 of 8); mean T2 0.993943 (first run alone 0.993943; summary.json 0.993943); clean 18 of 34 (first run alone 18; summary.json 18); T2 = 1 on 26. placement-v4: mean T2 0.994620, clean in 3 of 3 runs 19.

Guard: holds (0 of 42 placement-v5 rows with a P0, T0 or T1 failure, an error row or a status that is not ok).

Rule 1 does not hold: mean T2 0.994620 -> 0.993943, rise -0.000677 against a threshold of 0.005000 (floor 0.005).

Rule 2 does not hold: newly clean and counted (both rows clean, placement-v4 clean in no run): 1 (kitspace_aquarius); newly clean on a single row, not counted: none; lost: 2 (AzizLight_AzizLight, WordClock_v2.0_WordClock_v2). The rule needs 2 or more counted and none lost.
- lost, AzizLight_AzizLight, v5 run: T2 0.990196, T3 0, open connections 1 of 102 (deleted copper 0); router ok after 45.34 s of 300; unconnected items in routed_drc.json: [["Track [GND] on F.Cu, length 0.8871 mm", "Track [GND] on F.Cu, length 9.2497 mm"]].
- lost, AzizLight_AzizLight, v5 re-run: T2 0.990196, T3 0, open connections 1 of 102 (deleted copper 0); router ok after 51.501 s of 300; unconnected items in routed_drc.json: [["Track [GND] on F.Cu, length 0.8871 mm", "Track [GND] on F.Cu, length 9.2497 mm"]].
- lost, WordClock_v2.0_WordClock_v2, v5 run: T2 0.98, T3 0, open connections 1 of 50 (deleted copper 0); router ok after 26.996 s of 300; unconnected items in routed_drc.json: [["Track [+3V3] on F.Cu, length 1.3517 mm", "Pad 1 [+3V3] of U3 on F.Cu"]].
- lost, WordClock_v2.0_WordClock_v2, v5 re-run: T2 0.98, T3 0, open connections 1 of 50 (deleted copper 0); router ok after 52.231 s of 300; unconnected items in routed_drc.json: [["Track [+3V3] on F.Cu, length 1.3517 mm", "Pad 1 [+3V3] of U3 on F.Cu"]].

Rule 3 does not hold: up by .10 or more on a re-run board: none (on a single-row board, not counted: none); beyond the fall bound: re-run boards none, single-row boards none.

Boards up / down / same against placement-v4's mean: 1 / 2 / 31. Up: [["RX5808_diversityModule", 0.006803]]; down: [["AzizLight_AzizLight", -0.009804], ["WordClock_v2.0_WordClock_v2", -0.02]].

## The 8 boards placed differently from placement-v4 (run, re-run) beside placement-v4's 3 runs

| board | edge item under v4 | v5 T2 | v5 T3 | v5 clean | v5 open | v4 T2 | v4 T3 | v4 clean | v4 open | value - v4 mean |
|---|---|---|---|---|---|---|---|---|---|---|
| Arduino_Lipo_Storage_Discharger_Li | no | 1.0, 1.0 | 0, 0 | 1, 1 | 0, 0 | 1.0, 1.0, 1.0 | 0, 0, 0 | 1, 1, 1 | 0, 0, 0 | +0.000000 |
| AzizLight_AzizLight | no | 0.990196, 0.990196 | 0, 0 | 0, 0 | 1, 1 | 1.0, 1.0, 1.0 | 0, 0, 0 | 1, 1, 1 | 0, 0, 0 | -0.009804 |
| PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V | no | 1.0, 1.0 | 8, 8 | 0, 0 | 0, 0 | 1.0, 1.0, 1.0 | 8, 8, 8 | 0, 0, 0 | 0, 0, 0 | +0.000000 |
| RX5808_diversityModule | no | 1.0, 1.0 | 30, 30 | 0, 0 | 0, 0 | 0.989796, 0.989796, 1.0 | 30, 30, 30 | 0, 0, 0 | 1, 1, 0 | +0.006803 |
| SynthDrumTrigger_Synth_Drum_Trigge | no | 1.0, 1.0 | 0, 0 | 1, 1 | 0, 0 | 1.0, 1.0, 1.0 | 0, 0, 0 | 1, 1, 1 | 0, 0, 0 | +0.000000 |
| WordClock_v2.0_WordClock_v2 | no | 0.98, 0.98 | 0, 0 | 0, 0 | 1, 1 | 1.0, 1.0, 1.0 | 0, 0, 0 | 1, 1, 1 | 0, 0, 0 | -0.020000 |
| a123-battery-integration_BCM | yes | 0.993827, 0.993827 | 0, 0 | 0, 0 | 1, 1 | 0.993827, 0.993827, 0.993827 | 2, 2, 2 | 0, 0, 0 | 1, 1, 1 | +0.000000 |
| kitspace_aquarius | yes | 1.0, 1.0 | 0, 0 | 1, 1 | 0, 0 | 1.0, 1.0, 1.0 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 | +0.000000 |

Error types (T3) where a row has any: PSU-5V-6V-Dual9V_PSU-5V-: v5 [{"solder_mask_bridge": 8}, {"solder_mask_bridge": 8}], v4 run 1 {"solder_mask_bridge": 8}; RX5808_diversityModule: v5 [{"solder_mask_bridge": 30}, {"solder_mask_bridge": 30}], v4 run 1 {"solder_mask_bridge": 30}; a123-battery-integration: v5 [{}, {}], v4 run 1 {"copper_edge_clearance": 2}; kitspace_aquarius: v5 [{}, {}], v4 run 1 {"copper_edge_clearance": 1}.

The 6 changed boards with no edge item under placement-v4, one by one:
- Arduino_Lipo_Storage_Discharger_Lipo_Storage_Discharger: T2 1.0, 1.0 (v4 1.0, 1.0, 1.0); clean 1, 1 (v4 1, 1, 1); T3 0, 0 (v4 0, 0, 0); open connections 0, 0 (v4 0, 0, 0).
- AzizLight_AzizLight: T2 0.990196, 0.990196 (v4 1.0, 1.0, 1.0); clean 0, 0 (v4 1, 1, 1); T3 0, 0 (v4 0, 0, 0); open connections 1, 1 (v4 0, 0, 0).
- PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V: T2 1.0, 1.0 (v4 1.0, 1.0, 1.0); clean 0, 0 (v4 0, 0, 0); T3 8, 8 (v4 8, 8, 8); open connections 0, 0 (v4 0, 0, 0).
- RX5808_diversityModule: T2 1.0, 1.0 (v4 0.989796, 0.989796, 1.0); clean 0, 0 (v4 0, 0, 0); T3 30, 30 (v4 30, 30, 30); open connections 0, 0 (v4 1, 1, 0).
- SynthDrumTrigger_Synth_Drum_Trigger: T2 1.0, 1.0 (v4 1.0, 1.0, 1.0); clean 1, 1 (v4 1, 1, 1); T3 0, 0 (v4 0, 0, 0); open connections 0, 0 (v4 0, 0, 0).
- WordClock_v2.0_WordClock_v2: T2 0.98, 0.98 (v4 1.0, 1.0, 1.0); clean 0, 0 (v4 1, 1, 1); T3 0, 0 (v4 0, 0, 0); open connections 1, 1 (v4 0, 0, 0).

## The two boards with a copper_edge_clearance item under placement-v4

kitspace_aquarius:
- v5 run: T2 1.0, T3 0 ({}), clean yes; open connections 0 of 171 (unconnected items in routed_drc.json: 0; deleted copper 0); copper_edge_clearance items on the placed board: 0; on the routed board: 0.
- v5 re-run: T2 1.0, T3 0 ({}), clean yes; open connections 0 of 171 (unconnected items in routed_drc.json: 0; deleted copper 0); copper_edge_clearance items on the placed board: 0; on the routed board: 0.
- v4 run 1: T2 1.0, T3 1 ({"copper_edge_clearance": 1}), clean no; open connections 0 of 171 (unconnected items in routed_drc.json: 0; deleted copper 0); copper_edge_clearance items on the placed board: 1 [["error", "Board edge clearance violation (board setup constraints edge clearance 0.5000 mm; actual 0.4450 mm)", ["Segment on Edge.Cuts", "Pad 2 [/Inputs/POT00] of RV1 on B.Cu"]]]; on the routed board: 1 [["error", "Board edge clearance violation (board setup constraints edge clearance 0.5000 mm; actual 0.4450 mm)", ["Segment on Edge.Cuts", "Pad 2 [/Inputs/POT00] of RV1 on B.Cu"]]].

a123-battery-integration_BCM:
- v5 run: T2 0.993827, T3 0 ({}), clean no; open connections 1 of 162 (unconnected items in routed_drc.json: 1; deleted copper 0); copper_edge_clearance items on the placed board: 0; on the routed board: 0.
- v5 re-run: T2 0.993827, T3 0 ({}), clean no; open connections 1 of 162 (unconnected items in routed_drc.json: 1; deleted copper 0); copper_edge_clearance items on the placed board: 0; on the routed board: 0.
- v4 run 1: T2 0.993827, T3 2 ({"copper_edge_clearance": 2}), clean no; open connections 1 of 162 (unconnected items in routed_drc.json: 1; deleted copper 0); copper_edge_clearance items on the placed board: 2 [["error", "Board edge clearance violation (board setup constraints edge clearance 0.5000 mm; actual 0.4850 mm)", ["Segment on Edge.Cuts", "Pad 1 [GND] of D703 on F.Cu"]], ["error", "Board edge clearance violation (board setup constraints edge clearance 0.5000 mm; actual 0.4850 mm)", ["Segment on Edge.Cuts", "Pad 2 [Net-(D703-Pad2)] of D703 on F.Cu"]]]; on the routed board: 2 [["error", "Board edge clearance violation (board setup constraints edge clearance 0.5000 mm; actual 0.4850 mm)", ["Segment on Edge.Cuts", "Pad 1 [GND] of D703 on F.Cu"]], ["error", "Board edge clearance violation (board setup constraints edge clearance 0.5000 mm; actual 0.4850 mm)", ["Segment on Edge.Cuts", "Pad 2 [Net-(D703-Pad2)] of D703 on F.Cu"]]].

## Also reported

- The 26 single-row boards (placement-v4's placement, one route): T2 differs from one of placement-v4's 3 runs on 0 (none); clean differs on 0 (none); T3 differs on 0 (none). These are the router's differences on one placement, not the placer's.
- Below T2 = 1 on placement-v5: 8 ([["1-Wire-Wing-pcb_1-Wire_Wing", 0.979167], ["74Logic_SA_ADC_SA-ADC", 0.997768], ["AzizLight_AzizLight", 0.990196], ["WordClock_v2.0_WordClock_v2", 0.98], ["a123-battery-integration_BCM", 0.993827], ["cat-trainer_teensy_base_pcb", 0.940299], ["motor-3xdrv8833-hw_ver1", 0.928205], ["rgb-led_rgb-led-v2", 0.984615]]).
- Load: 1-minute load before the 11 routing calls [0.62, 1.27, 2.73, 1.36, 1.82, 2.15, 2.41, 2.99, 1.22, 1.49, 3.78] (first call 2026-10-11 12:38:31, last ended 2026-10-11 12:59:20; uptime after it 12:59:46 = 1.64 2.58 2.68); calls marked for load (above 6): 0, so no board was routed in a load window; highest 1-minute value in a row 4.75 (below the mark; a call runs 4 routes at a time). Router wall time [1494.5, 417.4] s, placer [27.4, 7.5] s, longest route 259.5 s of 300.
- DRC types at kicad-cli's cap: first run 7 boards, re-run 1; severity of those items in routed_drc.json: ['warning'] (no error type is at the cap, so no T3 count is cut).
- E0: p0_drc.json and routed_drc.json kept per board under runs/eval/<run id>/place-v1/ ({"placement-v5-place-v1-p1": 68, "placement-v5-place-v1-p1-rr": 16} files; 2 per board).

## Per board

| board | v5 rows | v4 T2 (mean of 3) | v5 T2 | diff | v4 clean runs | v5 clean rows |
|---|---|---|---|---|---|---|
| 1-Wire-Wing-pcb_1-Wire_Wing | 1 | 0.979167 | 0.979167 | +0.000000 | 0 | 0 |
| 16x12-bits-I2C_I2C_Servo | 1 | 1.000000 | 1.000000 | +0.000000 | 0 | 0 |
| 74Logic_SA_ADC_SA-ADC | 1 | 0.997768 | 0.997768 | +0.000000 | 0 | 0 |
| APC_AtariPunkConsole | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| AVR-ISP_level-shifter_AVR-ISP_level-shifter | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| Amiga-A1012-PCB_Amiga-A1012 | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| Arduino_Lipo_Storage_Discharger_Lipo_Storage_Discharger | 2 | 1.000000 | 1.000000 | +0.000000 | 3 | 2 |
| AzizLight_AzizLight | 2 | 1.000000 | 0.990196 | -0.009804 | 3 | 0 |
| Biscay_Blueeye_sipm-comp | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver | 1 | 1.000000 | 1.000000 | +0.000000 | 0 | 0 |
| HellScribe_HellScribe | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| IGN01A_IGN01A | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| Open-Source-Power-Supply_PowerSupply_PCB | 1 | 1.000000 | 1.000000 | +0.000000 | 0 | 0 |
| PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V | 2 | 1.000000 | 1.000000 | +0.000000 | 0 | 0 |
| PWRmeter_PWMeter | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| Phased-Array-Microphone-using-FPGA_SateliteMicrophone | 1 | 1.000000 | 1.000000 | +0.000000 | 0 | 0 |
| QRPCard_QRPCard | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| RX5808_diversityModule | 2 | 0.993197 | 1.000000 | +0.006803 | 0 | 0 |
| SynthDrumTrigger_Synth_Drum_Trigger | 2 | 1.000000 | 1.000000 | +0.000000 | 3 | 2 |
| Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2 | 1 | 1.000000 | 1.000000 | +0.000000 | 0 | 0 |
| WordClock_v2.0_WordClock_v2 | 2 | 1.000000 | 0.980000 | -0.020000 | 3 | 0 |
| a123-battery-integration_BCM | 2 | 0.993827 | 0.993827 | +0.000000 | 0 | 0 |
| basic_esp_board_basic_esp_board | 1 | 1.000000 | 1.000000 | +0.000000 | 0 | 0 |
| boards_shift-register-demo-v2 | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| boatcontrol_NonLatchingNO30A | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| cat-trainer_teensy_base_pcb | 1 | 0.940299 | 0.940299 | -0.000000 | 0 | 0 |
| kitspace_aquarius | 2 | 1.000000 | 1.000000 | +0.000000 | 0 | 2 |
| kitspace_led_driver | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| led_array_atmega8_led_array | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| motor-3xdrv8833-hw_ver1 | 1 | 0.928205 | 0.928205 | +0.000000 | 0 | 0 |
| one-shift-register_one-shift-register | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| ozinverter_ozinverterkicad | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |
| rgb-led_rgb-led-v2 | 1 | 0.984615 | 0.984615 | +0.000000 | 0 | 0 |
| two-daisy-chained-shift-registers_two-shift-registers | 1 | 1.000000 | 1.000000 | +0.000000 | 3 | 1 |

Generated by scoreboard/tools/gain_placement_v5_e7.py from the stored rows; numbers in the .json beside this file.
