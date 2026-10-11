# placement@v4 on place-v1 under placement scorer p1: the gate 2 run (placement-v4-place-v1-p1)

Status: p1, one run, no bar, no noise file. Referee, 2026-10-10, pcb-k9f. Placer tree c28ee7c; routed by the pin (fr-keepout v21, f5d8428, eval cce1b7c, 300 s, seed 0); evaluator e6; --jobs 4, CPUs 0-7,16-23; 9 foreground calls.

**Gate 2 reading: PASS.** Rows 34 (the suite's ids once each: True), scorer p1 on 34, P0 ok on 34 of 34, placer status ok on 34, p1 record complete: True, scorer error rows: 0.
Rule (fixed in the task before any row was read): PASS = 34 rows, scorer p1 on each, P0_ok on 34 of 34, placer status ok on 34, p1 record complete; FAIL = any P0 or placer failure; a scorer error row = one re-run, then NOT DECIDED (pcb-k9f, fixed before the rows were read).

line_gain: none (no bar and no noise file exist for place-v1 under p1). Hidden test: not run (no promote decision in this task). No comparison with the reference, grid or draft runs.

## Totals (one run)

- P0: 34/34; P0 failures: none; placer failures: none
- T0 failures: none
- Boards with T1 above 0: none
- Mean T2 0.99452 (summary.json: 0.99452); T2 = 1 on 27 of 34; T3 = 0 on 20
- Clean: 19 of 34; 19 of the 23 boards whose input_t3.n is 0
- Not clean among those 23: {"a123-battery-integration_BCM": {"copper_edge_clearance": 2}, "cat-trainer_teensy_base_pcb": ["T2"], "kitspace_aquarius": {"copper_edge_clearance": 1}, "rgb-led_rgb-led-v2": {"solder_mask_bridge": 1, "track_dangling": 1}}
- Censored (router row is a timeout): none; router failed: none; evaluator error rows: none
- Pad conflicts above 0: none; DRC types at kicad-cli's cap: {"74Logic_SA_ADC_SA-ADC": ["silk_overlap"], "Open-Source-Power-Supply_PowerSupply_PCB": ["silk_over_copper", "silk_overlap"], "PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V": ["silk_over_copper", "silk_overlap"], "Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2": ["silk_over_copper"], "ozinverter_ozinverterkicad": ["silk_over_copper", "silk_overlap"], "led_array_atmega8_led_array": ["silk_over_copper"], "motor-3xdrv8833-hw_ver1": ["silk_over_copper", "silk_overlap"]}
- T3 error types (boards, items): {"solder_mask_bridge": {"boards": 9, "items": 200}, "malformed_courtyard": {"boards": 2, "items": 16}, "courtyards_overlap": {"boards": 1, "items": 17}, "copper_edge_clearance": {"boards": 2, "items": 3}, "track_dangling": {"boards": 1, "items": 1}}
- Placer seconds: sum 24.9, longest 2.496 (74Logic_SA_ADC_SA-ADC); router seconds: sum 1390.5, longest 258.497 (motor-3xdrv8833-hw_ver1)
- Row checks: evaluator e6 on 34, the pin in 34, input sha equal to the suite file's on 34; highest 1-minute load stored in a row 4.97

## Boards below T2 = 1

Split by subtraction only (no net or pad is stored): open = connections the router returned unrouted (unconnected items of the kept routed_drc.json), deleted = lost beyond that, to copper the scorer deleted.

| board | T2 | required | lost | open in the returned board | lost to deleted copper | deleted copper items | router s | reroute time left s | job timeout s |
|---|---|---|---|---|---|---|---|---|---|
| 1-Wire-Wing-pcb_1-Wire_Wing | 0.9792 | 48 | 1 | 1 | 0 | 0 | 55.948 | 272.0 | 203 |
| 74Logic_SA_ADC_SA-ADC | 0.9978 | 448 | 1 | 1 | 0 | 0 | 214.026 | None | 203 |
| RX5808_diversityModule | 0.9898 | 98 | 1 | 1 | 0 | 0 | 31.76 | 264.6 | 203 |
| a123-battery-integration_BCM | 0.9938 | 162 | 1 | 1 | 0 | 0 | 92.148 | 241.0 | 203 |
| cat-trainer_teensy_base_pcb | 0.9403 | 67 | 4 | 4 | 0 | 0 | 52.469 | 273.0 | 203 |
| motor-3xdrv8833-hw_ver1 | 0.9282 | 195 | 14 | 14 | 0 | 0 | 258.497 | None | 203 |
| rgb-led_rgb-led-v2 | 0.9846 | 65 | 1 | 1 | 0 | 1 | 18.801 | 273.5 | 203 |

Kept files per board: placed and routed board, p0.json, p0_drc.json, routed_drc.json, router.log (runs/eval/placement-v4-place-v1-p1/place-v1/<board>/).

## Rows

| board | P0 | T0 | T1 | T2 | T3 | clean | input_t3.n | placer s | router s |
|---|---|---|---|---|---|---|---|---|---|
| 1-Wire-Wing-pcb_1-Wire_Wing | True | True | 0 | 0.9792 | 11 | False | 11 | 0.465 | 55.948 |
| 16x12-bits-I2C_I2C_Servo | True | True | 0 | 1.0000 | 26 | False | 26 | 0.565 | 29.06 |
| 74Logic_SA_ADC_SA-ADC | True | True | 0 | 0.9978 | 96 | False | 96 | 2.496 | 214.026 |
| APC_AtariPunkConsole | True | True | 0 | 1.0000 | 0 | True | 0 | 0.63 | 7.324 |
| AVR-ISP_level-shifter_AVR-ISP_level-shifter | True | True | 0 | 1.0000 | 0 | True | 0 | 0.464 | 41.889 |
| Amiga-A1012-PCB_Amiga-A1012 | True | True | 0 | 1.0000 | 0 | True | 0 | 0.515 | 14.35 |
| Arduino_Lipo_Storage_Discharger_Lipo_Storage_Discharger | True | True | 0 | 1.0000 | 0 | True | 0 | 0.665 | 31.648 |
| AzizLight_AzizLight | True | True | 0 | 1.0000 | 0 | True | 0 | 0.68 | 44.059 |
| Biscay_Blueeye_sipm-comp | True | True | 0 | 1.0000 | 0 | True | 0 | 0.515 | 209.549 |
| E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver | True | True | 0 | 1.0000 | 14 | False | 16 | 0.618 | 8.782 |
| HellScribe_HellScribe | True | True | 0 | 1.0000 | 0 | True | 0 | 0.618 | 12.71 |
| IGN01A_IGN01A | True | True | 0 | 1.0000 | 0 | True | 0 | 0.515 | 11.167 |
| Open-Source-Power-Supply_PowerSupply_PCB | True | True | 0 | 1.0000 | 12 | False | 12 | 0.916 | 9.79 |
| PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V | True | True | 0 | 1.0000 | 8 | False | 8 | 1.687 | 32.432 |
| PWRmeter_PWMeter | True | True | 0 | 1.0000 | 0 | True | 0 | 0.364 | 21.473 |
| Phased-Array-Microphone-using-FPGA_SateliteMicrophone | True | True | 0 | 1.0000 | 12 | False | 12 | 0.465 | 8.024 |
| QRPCard_QRPCard | True | True | 0 | 1.0000 | 0 | True | 0 | 0.923 | 13.191 |
| RX5808_diversityModule | True | True | 0 | 0.9898 | 30 | False | 30 | 0.575 | 31.76 |
| SynthDrumTrigger_Synth_Drum_Trigger | True | True | 0 | 1.0000 | 0 | True | 0 | 0.475 | 8.285 |
| Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2 | True | True | 0 | 1.0000 | 17 | False | 17 | 0.414 | 14.637 |
| WordClock_v2.0_WordClock_v2 | True | True | 0 | 1.0000 | 0 | True | 0 | 0.419 | 9.462 |
| a123-battery-integration_BCM | True | True | 0 | 0.9938 | 2 | False | 0 | 0.67 | 92.148 |
| basic_esp_board_basic_esp_board | True | True | 0 | 1.0000 | 2 | False | 2 | 0.364 | 9.105 |
| boards_shift-register-demo-v2 | True | True | 0 | 1.0000 | 0 | True | 0 | 0.519 | 8.133 |
| boatcontrol_NonLatchingNO30A | True | True | 0 | 1.0000 | 0 | True | 0 | 0.935 | 36.853 |
| cat-trainer_teensy_base_pcb | True | True | 0 | 0.9403 | 0 | False | 0 | 0.515 | 52.469 |
| kitspace_aquarius | True | True | 0 | 1.0000 | 1 | False | 0 | 1.687 | 20.873 |
| kitspace_led_driver | True | True | 0 | 1.0000 | 0 | True | 0 | 0.57 | 10.469 |
| led_array_atmega8_led_array | True | True | 0 | 1.0000 | 0 | True | 0 | 0.881 | 13.341 |
| motor-3xdrv8833-hw_ver1 | True | True | 0 | 0.9282 | 4 | False | 4 | 0.615 | 258.497 |
| one-shift-register_one-shift-register | True | True | 0 | 1.0000 | 0 | True | 0 | 0.465 | 8.596 |
| ozinverter_ozinverterkicad | True | True | 0 | 1.0000 | 0 | True | 0 | 1.498 | 11.0 |
| rgb-led_rgb-led-v2 | True | True | 0 | 0.9846 | 2 | False | 0 | 0.414 | 18.801 |
| two-daisy-chained-shift-registers_two-shift-registers | True | True | 0 | 1.0000 | 0 | True | 0 | 0.815 | 20.672 |

## p1 record (PROTOCOL section 11, Limits of p1)

- Before any routing, 2026-10-10 18:48:38: HEAD 34b1489c57831d7e10ad3795894324af90cc9044; `git status --porcelain -- eval router` printed nothing; `git diff --stat c7abc45 HEAD -- eval`: 1 file changed, 1 insertion(+) (eval/RELEASES); eval/VERSION e6; publish.same_eval_tree(c7abc45, HEAD) = True; SCORER constant p1; placer diff c28ee7c..HEAD and pin diff f5d8428..HEAD empty; registered version 4.
- p1 line of eval/RELEASES: p1 c7abc45a1fc996faf9eb8cfd5c24bc9e874b158d 77c55617fa3ce0f2eeed714b3921e00642f87a3c comms/rfc/2026-10-10-place-v1-release.md
- after-batch-1, 2026-10-10 18:52:18: HEAD 34b1489, eval and router status clean, meta .key.scorer p1
- at-end, 2026-10-10 19:07:43: HEAD 34b1489, eval and router status clean, meta .key.scorer p1

## Load lines (uptime's three numbers; first line of /proc/pressure/cpu)

- 2026-10-10 18:48:38 before batch 1: 0.32 1.99 3.85; some avg10=0.00 avg60=0.00 avg300=0.04 total=13725223455
- 2026-10-10 18:52:18 after batch 1: 2.41 2.12 3.52; some avg10=0.18 avg60=0.05 avg300=0.03 total=13725867281
- 2026-10-10 18:53:10 after batch 2: 3.80 2.60 3.61; some avg10=0.03 avg60=0.08 avg300=0.04 total=13726117442
- 2026-10-10 18:56:51 after batch 3: 1.20 2.07 3.21; some avg10=0.00 avg60=0.00 avg300=0.00 total=13726523246
- 2026-10-10 18:57:33 after batch 4: 1.89 2.17 3.19; some avg10=0.08 avg60=0.06 avg300=0.01 total=13726746398
- 2026-10-10 18:58:25 after batch 5: 2.42 2.28 3.17; some avg10=0.11 avg60=0.09 avg300=0.02 total=13726956956
- 2026-10-10 19:00:20 after batch 6: 1.50 1.99 2.96; some avg10=0.00 avg60=0.04 avg300=0.01 total=13727312526
- 2026-10-10 19:01:36 after batch 7: 2.65 2.27 2.98; some avg10=0.02 avg60=0.09 avg300=0.03 total=13727600937
- 2026-10-10 19:06:04 after batch 8: 1.03 1.85 2.66; some avg10=0.00 avg60=0.00 avg300=0.00 total=13728158145
- 2026-10-10 19:06:57 after batch 9: 0.98 1.69 2.56; some avg10=0.09 avg60=0.05 avg300=0.00 total=13728312653

Files: runs/eval/placement-v4-place-v1-p1/place-v1/ (rows.jsonl, summary.json, p1_record.json, meta.json); this report's numbers are in the .json next to it; tool runs/referee/placement-v4-p1/report.py.
