# place-v1: placement@v2 gate 1 legality run (placement-v2-place-v1-draft)

INFORMATIONAL. Draft scorer (e6 material, in no release). This run counts only as the pass/fail legality
check of the placement line's gate 1. No comparison with the champion or with the references is made here.

- Suite: data/manifests/place-v1.json at commit 22d093f (sha256 d8931d1c9954), 35 boards; rows for 35.
- Placer: commit e1bac4a, `uv run python -m router.place.placer INPUT.kicad_pcb FIXED.json OUT.kicad_pcb --budget-s 300`, cap 300 s, run from that commit's tree.
- Inner router: fr-keepout v19 (6263c98, eval 55827e7), 300 s, seed 0. T0 is against the placed board.
- Run: 4 jobs on CPUs 8-15,24-31, started 2026-10-09T21:45:00; rows in runs/eval/placement-v2-place-v1-draft/place-v1/rows.jsonl.

GATE 1 VERDICT: PASS

## Totals

- P0 fails 0, T0 fails 0, boards with T1 above 0: 0, boards with pad_conflicts above 0: 0.
- Mean T2 0.987821; T2 = 1 on 28 of 35; T3 = 0 on 20 of 35; clean 17 of 35.
- Slowest board (router): motor-3xdrv8833-hw_ver1, 271.636 s. Router total 1840.0 s; placer total 31.1 s (max 2.99 s).
- KiCad DRC report cap (199 per type, 499 for clearance): reached on 8 boards, types silk_over_copper, silk_overlap. These types are warnings: they are in none of P0, T1 and T3 (T1 counts copper contacts by geometry; P0's courtyards_overlap fails closed when capped). Boards: 74Logic_SA_ADC_SA-ADC, Open-Source-Power-Supply_PowerSupply_PCB, PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V, SynthDrumTrigger_Synth_Drum_Trigger, Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2, led_array_atmega8_led_array, motor-3xdrv8833-hw_ver1, ozinverter_ozinverterkicad.
- Run checks (boards listed when a check fails): placer_not_ok 0; router_not_ok 0; free_differs_from_manifest 0; capped 8; t1_kinds_total_differs 0; kinds_error 0; affinity_outside 0; flags_censored 0.

## Grid packing fit (no routing)

The grid packer alone (eval/grid_pack.py, strict row rule) fits 25 of 35 boards. Boards that do not fit (first part without a spot, parts placed of free):
- Arduino_Lipo_Storage_Discharger_Lipo_Storage_Discharger: U3 (28 of 36)
- AzizLight_AzizLight: SW2 (49 of 53)
- AVR-ISP_level-shifter_AVR-ISP_level-shifter: SW1 (19 of 21)
- E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver: U1 (38 of 42)
- WordClock_v2.0_WordClock_v2: U4 (21 of 22)
- RX5808_diversityModule: SMA_E1 (39 of 42)
- boards_shift-register-demo-v2: U2 (32 of 33)
- boatcontrol_NonLatchingNO30A: K115 (14 of 16)
- cat-trainer_teensy_base_pcb: U3 (12 of 15)
- led_array_atmega8_led_array: IC1 (51 of 61)

## Boards

| board | free | P0 | pad conflicts | T0 | T1 (pad to pad / with track, via, zone) | T2 | T3 (by type) | router s |
|---|---|---|---|---|---|---|---|---|
| 1-Wire-Wing-pcb_1-Wire_Wing | 18 | ok | 0 | ok | 0 (0 / 0) | 0.9375 | 23 (clearance 4, hole_clearance 6, solder_mask_bridge 13) | 68.623 |
| 16x12-bits-I2C_I2C_Servo | 32 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 26 (solder_mask_bridge 26) | 17.302 |
| 74Logic_SA_ADC_SA-ADC | 184 | ok | 0 | ok | 0 (0 / 0) | 0.921875 | 104 (clearance 7, hole_to_hole 1, solder_mask_bridge 96) | 269.302 |
| APC_AtariPunkConsole | 21 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 7 (solder_mask_bridge 7) | 7.693 |
| AVR-ISP_level-shifter_AVR-ISP_level-shifter | 21 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 31.889 |
| Amiga-A1012-PCB_Amiga-A1012 | 16 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 15.526 |
| Arduino_Lipo_Storage_Discharger_Lipo_Storage_Discharger | 36 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 12.203 |
| AzizLight_AzizLight | 53 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 22.397 |
| Biscay_Blueeye_sipm-comp | 51 | ok | 0 | ok | 0 (0 / 0) | 0.9950738916256158 | 0 (-) | 146.243 |
| E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver | 42 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 12 (malformed_courtyard 12) | 64.575 |
| HellScribe_HellScribe | 49 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 20.771 |
| IGN01A_IGN01A | 20 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 9.409 |
| Open-Source-Power-Supply_PowerSupply_PCB | 45 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 12 (solder_mask_bridge 12) | 15.066 |
| PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V | 86 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 11 (solder_mask_bridge 11) | 39.095 |
| PWRmeter_PWMeter | 13 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 8.637 |
| Phased-Array-Microphone-using-FPGA_SateliteMicrophone | 16 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 12 (solder_mask_bridge 12) | 8.348 |
| QRPCard_QRPCard | 31 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 2 (copper_edge_clearance 2) | 59.865 |
| RX5808_diversityModule | 42 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 30 (solder_mask_bridge 30) | 104.507 |
| SynthDrumTrigger_Synth_Drum_Trigger | 26 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 7.68 |
| Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2 | 7 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 17 (courtyards_overlap 17) | 43.86 |
| WordClock_v2.0_WordClock_v2 | 22 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 29.474 |
| a123-battery-integration_BCM | 56 | ok | 0 | ok | 0 (0 / 0) | 0.9938271604938271 | 0 (-) | 139.23 |
| anima_MotorDrive | 53 | ok | 0 | ok | 0 (0 / 0) | 0.9921259842519685 | 0 (-) | 79.284 |
| basic_esp_board_basic_esp_board | 19 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 2 (malformed_courtyard 2) | 10.559 |
| boards_shift-register-demo-v2 | 33 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 11.409 |
| boatcontrol_NonLatchingNO30A | 16 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 14.564 |
| cat-trainer_teensy_base_pcb | 15 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 4 (hole_to_hole 2, solder_mask_bridge 2) | 109.05 |
| kitspace_aquarius | 70 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 27.832 |
| kitspace_led_driver | 19 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 13.304 |
| led_array_atmega8_led_array | 61 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 71.509 |
| motor-3xdrv8833-hw_ver1 | 59 | ok | 0 | ok | 0 (0 / 0) | 0.7487179487179487 | 10 (clearance 1, hole_clearance 2, hole_to_hole 2, solder_mask_bridge 4, track_dangling 1) | 271.636 |
| one-shift-register_one-shift-register | 17 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 20.642 |
| ozinverter_ozinverterkicad | 60 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 14.507 |
| rgb-led_rgb-led-v2 | 14 | ok | 0 | ok | 0 (0 / 0) | 0.9846153846153847 | 2 (solder_mask_bridge 2) | 21.685 |
| two-daisy-chained-shift-registers_two-shift-registers | 34 | ok | 0 | ok | 0 (0 / 0) | 1.0 | 0 (-) | 32.315 |

## Notes

- The PLAN's expectation (builder, informational: P0 pass on all, pad_conflicts 0, T1 0): measured P0 pass on 35 of 35, pad_conflicts 0 on 35 of 35, T1 0 on 35 of 35.
- Boards below T2 = 1 (7): motor-3xdrv8833-hw_ver1 0.7487, 74Logic_SA_ADC_SA-ADC 0.9219, 1-Wire-Wing-pcb_1-Wire_Wing 0.9375, rgb-led_rgb-led-v2 0.9846, anima_MotorDrive 0.9921, a123-battery-integration_BCM 0.9938, Biscay_Blueeye_sipm-comp 0.9951.
- Runs at the time cap (censored): 0; placer failures 0; router failures 0; scorer errors 0.
- line_gain: none recorded. Gate 1 is a legality check; the placement line has no best on a release and suite yet (the scorer is a draft, place-v1 is not frozen, no noise floor).
- hidden_test: not run (no promote decision, no gate 3 request).
