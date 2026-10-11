# place-v1 under e7: noise floor and bar (pcb-cead, release e7 step 3, part B)

Suite place-v1 (34 real boards, manifest 90f48f35), placement scorer p1 (release c7abc45) beside evaluator e7 (release fdd5eef), inner router pin f5d8428 (300 s, seed 0), --jobs 4 --cpus 0-7,16-23, 3 runs per column.
A measurement: NO line_gain verdict, no promotion, no champions.json change. No reference run of place-v1 under p1 or e7.

## Floor
- Champion pipeline (grid packing + the pin; no placer is promoted): SE of a difference of two mean T2s 0.001002 (from the run means: 0.000168); floor = max(2.5 x SE, .005) = 0.005000. The Gain rules use this floor.
- Line's best, NOT the champion (placement-v4): SE 0.000245 (from the run means: 0.000245); floor 0.005000. Ratio of the two floors: 1.0.
- Synthetic boards: none in place-v1.

## Runs
| column | run | mean T2 | P0 pass | T2 = 1 | clean | T1 above 0 | router s | placer s | waves s | highest load (rows / recorder) |
|---|---|---|---|---|---|---|---|---|---|---|
| grid | grid-place-v1-p1-aa1-e7 | 0.722338 | 26 of 34 | 12 | 8 | 2 | 2898.9 | 4.8 | 1949.0 | 4.32 / 2.78 |
| grid | grid-place-v1-p1-aa2-e7 | 0.722505 | 26 of 34 | 12 | 8 | 2 | 2863.9 | 4.8 | 1920.0 | 16.4 / 16.4 |
| grid | grid-place-v1-p1-aa3-e7 | 0.722275 | 26 of 34 | 12 | 8 | 2 | 2887.5 | 4.7 | 1931.0 | 5.26 / 3.85 |
| placement-v4 | placement-v4-place-v1-p1-e7 | 0.994520 | 34 of 34 | 27 | 19 | 0 | 1390.5 | 24.9 | None | 4.97 / None |
| placement-v4 | placement-v4-place-v1-p1-aa2-e7 | 0.994520 | 34 of 34 | 27 | 19 | 0 | 1407.2 | 24.6 | 984.0 | 4.0 / 3.26 |
| placement-v4 | placement-v4-place-v1-p1-aa3-e7 | 0.994820 | 34 of 34 | 28 | 19 | 0 | 1406.8 | 25.5 | 997.0 | 55.09 / 55.09 |
Longest router wall time on a board: 263.59 s (budget 300 s).
- DRC report caps (199 per type, 499 for clearance), grid-place-v1-p1-aa1-e7: 7 boards, types ['silk_over_copper', 'silk_overlap']; capped types of error severity: none.
- DRC report caps (199 per type, 499 for clearance), grid-place-v1-p1-aa2-e7: 7 boards, types ['silk_over_copper', 'silk_overlap']; capped types of error severity: none.
- DRC report caps (199 per type, 499 for clearance), grid-place-v1-p1-aa3-e7: 7 boards, types ['silk_over_copper', 'silk_overlap']; capped types of error severity: none.
- DRC report caps (199 per type, 499 for clearance), placement-v4-place-v1-p1-e7: 7 boards, types ['silk_over_copper', 'silk_overlap']; capped types of error severity: none.
- DRC report caps (199 per type, 499 for clearance), placement-v4-place-v1-p1-aa2-e7: 7 boards, types ['silk_over_copper', 'silk_overlap']; capped types of error severity: none.
- DRC report caps (199 per type, 499 for clearance), placement-v4-place-v1-p1-aa3-e7: 7 boards, types ['silk_over_copper', 'silk_overlap']; capped types of error severity: none.
Grid: the board with most of the run-to-run variance is one-shift-register_one-shift-register (53 percent).
Censored rows, scorer errors: none in the 6 runs. waves s = the recorder's wall time of the 9 routing calls (run 1 of placement-v4 was recorded elsewhere: 18 min by its report).
The grid's P0 failures (no grid fit; T2 = 0 by rule), the same boards in each run: AVR-ISP_level-shifter_AVR-ISP_level-shifter, Arduino_Lipo_Storage_Discharger_Lipo_Storage_Discharger, AzizLight_AzizLight, E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver, boards_shift-register-demo-v2, boatcontrol_NonLatchingNO30A, cat-trainer_teensy_base_pcb, led_array_atmega8_led_array.

## Grid: noisy boards
| board | run 1 | run 2 | run 3 | spread | clean flips |
|---|---|---|---|---|---|
| 1-Wire-Wing-pcb_1-Wire_Wing | 0.8958 | 0.9167 | 0.8958 | 0.012028 | False |
| 74Logic_SA_ADC_SA-ADC | 0.7946 | 0.7991 | 0.7969 | 0.002232 | False |
| Amiga-A1012-PCB_Amiga-A1012 | 0.9381 | 0.9381 | 0.9485 | 0.005952 | False |
| Biscay_Blueeye_sipm-comp | 0.9113 | 0.9064 | 0.9113 | 0.002844 | False |
| one-shift-register_one-shift-register | 0.6667 | 0.6364 | 0.6364 | 0.017495 | False |
| two-daisy-chained-shift-registers_two-shift-registers | 0.9062 | 0.9219 | 0.9219 | 0.009021 | False |
Boards that differ in P0, T1 or T3 only: none.

## placement-v4 (the line's best, not the champion): boards below 1 in run 1, and boards that differ
| board | run 1 | run 2 | run 3 | differs |
|---|---|---|---|---|
| 1-Wire-Wing-pcb_1-Wire_Wing | 0.9792 (lost 1: open 1, deleted 0; T3 11) | 0.9792 (lost 1: open 1, deleted 0; T3 11) | 0.9792 (lost 1: open 1, deleted 0; T3 11) | no |
| 74Logic_SA_ADC_SA-ADC | 0.9978 (lost 1: open 1, deleted 0; T3 96) | 0.9978 (lost 1: open 1, deleted 0; T3 96) | 0.9978 (lost 1: open 1, deleted 0; T3 96) | no |
| RX5808_diversityModule | 0.9898 (lost 1: open 1, deleted 0; T3 30) | 0.9898 (lost 1: open 1, deleted 0; T3 30) | 1.0000 (lost 0: open 0, deleted 0; T3 30; MARKED) | yes |
| a123-battery-integration_BCM | 0.9938 (lost 1: open 1, deleted 0; T3 2) | 0.9938 (lost 1: open 1, deleted 0; T3 2) | 0.9938 (lost 1: open 1, deleted 0; T3 2; MARKED) | no |
| cat-trainer_teensy_base_pcb | 0.9403 (lost 4: open 4, deleted 0; T3 0) | 0.9403 (lost 4: open 4, deleted 0; T3 0) | 0.9403 (lost 4: open 4, deleted 0; T3 0) | no |
| motor-3xdrv8833-hw_ver1 | 0.9282 (lost 14: open 14, deleted 0; T3 4) | 0.9282 (lost 14: open 14, deleted 0; T3 4) | 0.9282 (lost 14: open 14, deleted 0; T3 4) | no |
| rgb-led_rgb-led-v2 | 0.9846 (lost 1: open 1, deleted 1; T3 2) | 0.9846 (lost 1: open 1, deleted 1; T3 2) | 0.9846 (lost 1: open 1, deleted 1; T3 2) | no |
lost = connections not legally complete (tiers.detail.unconnected_legal); open = unconnected items in the board as the router returned it (routed_drc.json); deleted = copper items the scorer deleted.
- placement-v4-place-v1-p1-aa2-e7: the placed board's sha256 equals run 1's on 34 of 34 boards.
- placement-v4-place-v1-p1-aa3-e7: the placed board's sha256 equals run 1's on 34 of 34 boards.

## Side by side (no verdict)
- grid: 3-run mean T2 0.722373, P0 fails [8, 8, 8] per run.
- placement-v4: 3-run mean T2 0.994620, P0 fails [0, 0, 0] per run.
- floor 0.005000.

## Grid rows with T1 above 0: what the two DRC files show
| run | board | T1 | row: tiers.detail.shorts | routed_drc.json short items (kinds) | p0_drc.json short items | same items in p0_drc.json |
|---|---|---|---|---|---|---|
| grid-place-v1-p1-aa1-e7 | Amiga-A1012-PCB_Amiga-A1012 | 1 | {"net_contacts": 0, "netless_contacts": 3, "netless_bridges": 1, "kicad_short_violations": 0} | 0 | 0 | {"by_uuid": 0, "by_description": 0} |
| grid-place-v1-p1-aa1-e7 | RX5808_diversityModule | 6 | {"net_contacts": 6, "netless_contacts": 0, "netless_bridges": 0, "kicad_short_violations": 6} | 6 {'pad to pad': 6} | 6 | {"by_uuid": 6, "by_description": 6} |
| grid-place-v1-p1-aa2-e7 | Amiga-A1012-PCB_Amiga-A1012 | 1 | {"net_contacts": 0, "netless_contacts": 3, "netless_bridges": 1, "kicad_short_violations": 0} | 0 | 0 | {"by_uuid": 0, "by_description": 0} |
| grid-place-v1-p1-aa2-e7 | RX5808_diversityModule | 6 | {"net_contacts": 6, "netless_contacts": 0, "netless_bridges": 0, "kicad_short_violations": 6} | 6 {'pad to pad': 6} | 6 | {"by_uuid": 6, "by_description": 6} |
| grid-place-v1-p1-aa3-e7 | Amiga-A1012-PCB_Amiga-A1012 | 1 | {"net_contacts": 0, "netless_contacts": 3, "netless_bridges": 1, "kicad_short_violations": 0} | 0 | 0 | {"by_uuid": 0, "by_description": 0} |
| grid-place-v1-p1-aa3-e7 | RX5808_diversityModule | 6 | {"net_contacts": 6, "netless_contacts": 0, "netless_bridges": 0, "kicad_short_violations": 6} | 6 {'pad to pad': 6} | 6 | {"by_uuid": 6, "by_description": 6} |
Short items = violations of type shorting_items or tracks_crossing.
Where routed_drc.json holds 0 short items and T1 is above 0, the T1 is the scorer's own count stored in the row (tiers.detail.shorts), not a KiCad DRC item: the two files do not show which items it is.

## Load
Rule: a wave whose 1-minute load was above 6 before it started is marked; no run is dropped.
- MARKED grid-place-v1-p1-aa2-e7 waves [4, 5] (1-minute load before: [13.8, 6.18]): Open-Source-Power-Supply_PowerSupply_PCB, PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V, PWRmeter_PWMeter, Phased-Array-Microphone-using-FPGA_SateliteMicrophone, QRPCard_QRPCard, RX5808_diversityModule, SynthDrumTrigger_Synth_Drum_Trigger, Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2.
- MARKED placement-v4-place-v1-p1-aa3-e7 waves [4, 5, 6] (1-minute load before: [48.45, 23.55, 13.63]): Open-Source-Power-Supply_PowerSupply_PCB, PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V, PWRmeter_PWMeter, Phased-Array-Microphone-using-FPGA_SateliteMicrophone, QRPCard_QRPCard, RX5808_diversityModule, SynthDrumTrigger_Synth_Drum_Trigger, Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2, WordClock_v2.0_WordClock_v2, a123-battery-integration_BCM, basic_esp_board_basic_esp_board, boards_shift-register-demo-v2.
- grid-place-v1-p1-aa2-e7: ended above 6 in an unmarked wave: Biscay_Blueeye_sipm-comp (16.4).
- placement-v4-place-v1-p1-aa3-e7: ended above 6 in an unmarked wave: Biscay_Blueeye_sipm-comp (55.09).
- Reading calls on file: 5 (in the report's JSON; they say whether a burst is still on, not who caused it).

## Files
- Noise file: scoreboard/noise/e7-place-v1.json
- Bar (per board the mean T2 of the grid's 3 runs): scoreboard/baselines/grid-e7-place-v1.json. scoreboard/champions.json is unchanged and has no place-v1 entry.
- Generator: scoreboard/tools/noise_place_e7.py

## Row source under e7 (what this report is made of)
Rows: the stored p1 runs' placed and routed boards scored again under e7 (pcb-iy84), composed into run folders runs/eval/<stored id>-e7 by scoreboard/tools/compose_place_e7.py; nothing was routed or placed again (letter A of the pad-model request; runs/referee/e7-rescore/PLAN.md lines 34-35). A board with no routed board keeps the suite's P0 row (T2 = 0).
- The times, loads, marks, cpus and jobs in this report are the stored routing runs' (2026-10-10); the e7 re-score routed nothing.
- Runs: grid-place-v1-p1-aa1-e7 = grid-place-v1-p1-aa1 scored again; grid-place-v1-p1-aa2-e7 = grid-place-v1-p1-aa2 scored again; grid-place-v1-p1-aa3-e7 = grid-place-v1-p1-aa3 scored again; placement-v4-place-v1-p1-e7 = placement-v4-place-v1-p1 scored again; placement-v4-place-v1-p1-aa2-e7 = placement-v4-place-v1-p1-aa2 scored again; placement-v4-place-v1-p1-aa3-e7 = placement-v4-place-v1-p1-aa3 scored again.

## e6 to e7 on place-v1
- Rows whose tier vector (T0..T5 (wl ratio, vias, runtime), clean_pass, flags) differs from the stored e6 row, per run: grid-place-v1-p1-aa1-e7: 0 of 26 scored again; grid-place-v1-p1-aa2-e7: 0 of 26 scored again; grid-place-v1-p1-aa3-e7: 0 of 26 scored again; placement-v4-place-v1-p1-e7: 0 of 34 scored again; placement-v4-place-v1-p1-aa2-e7: 0 of 34 scored again; placement-v4-place-v1-p1-aa3-e7: 0 of 34 scored again.
- Boards that differ: none. The pad-model request (comms/rfc/2026-10-11-pad-model-drill-offset.md) named PWRmeter_PWMeter on place-v1 and predicted that no key moves there. Boards that differ and are not named by the request: none.
- Beside the published p1 numbers (scoreboard/noise/p1-place-v1.json, scoreboard/baselines/grid-p1-place-v1.json): floor 0.005 -> 0.005; SE 0.001002 -> 0.001002; bar mean T2 0.722373 -> 0.722373; boards with another bar T2 in a run: 0; with another clean status in a run: 0.

## Checks replaced (bead rule R2: a check that cannot hold or cannot fail for a row scored again)
- summary.json = summarize(rows): the composer writes the summary from the composed rows, so the check cannot fail; in its place the composer compares the e7 summary with the stored run's summary.json and lists the keys that differ (place-composed-record.json: summary_keys_that_differ_from_stored)
- the rows' evaluator label: written by the composer; the witness is each row's table.json row (exit 0, evaluator e7, cap 200, three sha_ok flags), its child tier vector equal to tiers-full.json, and the child's input and routed sha256 equal to the stored row's sha256.placed and sha256.routed
- P0 under e7: not computed again; eval/placement.py and the eval modules it imports are the same blobs at fdd5eef as at c7abc45 (git diff, checked by the composer)
- KiCad DRC JSON (routed_drc.json, p0_drc.json): the routing-time reports of the same board files, reached through the composed folders' links; the re-score kept no DRC JSON (E0 is met for the tier vector only: pcb-37dp)
- the wave recorder's loads, marks and wall times, cpus and jobs: the stored runs' (no routing under e7)
- t1_kinds and t3_kinds of a row: the stored values, kept only where the e7 tier vector leaves T1, detail.shorts and detail.error_types as stored (the composer sets them to null elsewhere and lists the rows)
