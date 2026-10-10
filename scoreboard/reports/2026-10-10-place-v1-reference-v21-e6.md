# place-v1 references routed by the frozen router (fr-keepout v21, f5d8428) under e6: informational

Bead pcb-6wn step 1. place-v1 is not released, so this is not a result: no noise floor, no line_gain, no hidden test.
One run per board (the re-run rule aside); no spread is measured here.

## What ran
- Suite: data/manifests/place-v1.json (sha256 d8931d1c9954, last commit 22d093f), 35 boards; 175 of 175 lines OK (sha256sum -c --quiet, exit 0, from data/boards/placement).
- Source: each board's reference placement (reference.kicad_pcb), P0, then the pinned router, then T0..T5 against the placed board.
- Pin (from meta.json and every row): commit f5d8428, eval commit cce1b7c, budget 300.0 s, seed 0; router tree runs/eval/_trees/f5d84280d102-eval-cce1b7cd7646. The pin was passed by flags; eval/e2e.py INNER_ROUTER is unchanged (it still names v19).
- Scoring tree: the main tree at 82570db (eval/e2e.py scorer "e6-draft"; tiers.evaluator in the rows: e6). git diff --stat cce1b7c -- eval: eval/RELEASES | 1 +; 1 file changed, 1 insertion(+).
- Run ids: place-v1-reference-v21-e6 (35 rows), place-v1-reference-v21-e6-rr (1 row). Rows, router.log and routed_drc.json: runs/eval/<id>/place-v1/ (router.log and routed_drc.json present for 35 of 35 boards).

## Totals (first run, 35 boards)
- P0 fails 0, T0 fails 0, boards with T1 above 0: 0.
- Mean T2 0.999775; T2 = 1 on 34 of 35; T3 = 0 on 23 of 35.
- Clean 22 of 35: the clean ceiling of the human placement with this router and release, one run.
- Censored (router at the time cap): 0. Router seconds: total 1049.0, longest 238.232 (74Logic_SA_ADC_SA-ADC).
- Boards with router time within 30 s of 300 s: none (one run each).

## The check and its classes
Rule, fixed in the bead before any row was read: a board passes when P0 ok, T0 ok, T1 0 and T2 = 1.0 with the router inside 300 s. Every board that does not pass is run once more (place-v1-reference-v21-e6-rr).
- pass (first run): 34.
- 1 of 2 (fail, then pass): 0.
- dropped (fail in both runs): 1: anima_MotorDrive (tier T2).
- evaluator error rows: 0.
- Kept: 34 of 35. Over the kept boards (first run): mean T2 1.0, clean 22 of 34, T3 = 0 on 22.
Nothing is removed from data/: the lists go into the suite file in step 2.

## Below T2 = 1: anima_MotorDrive
- First run: T2 0.992126 (1 of 127 connections missing), deleted_copper 0, T3 0, router 60.884 s. Re-run: T2 0.992126, 1 missing, deleted_copper 0, router 49.506 s; routed length 1533.3501 and 1533.3501 mm.
- router.log, first run / re-run: fr_final.unrouted 2 / 2, fr_final.violations 0 / 0, total_s 60.78 / 49.4, job_timeout_s 203 / 203, fallback added 1 / 1, fallback cleanup deleted 6 / 6, unconnected after fallback 1 / 1.
- Reading: the scorer deletes no copper here; the router returns the board with a connection missing. Its total time is below the job timeout in both runs, so this is not the bead's "unrouted at the job timeout" case: the router stopped before its budget. Why it stopped is not read here.

## Boards that are not clean (first run)
board | class | T2 | T3 | t3_kinds
--- | --- | --- | --- | ---
1-Wire-Wing-pcb_1-Wire_Wing | pass | 1.0 | 11 | by_type.solder_mask_bridge 11
16x12-bits-I2C_I2C_Servo | pass | 1.0 | 26 | by_type.solder_mask_bridge 26
74Logic_SA_ADC_SA-ADC | pass | 1.0 | 96 | by_type.solder_mask_bridge 96
E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver | pass | 1.0 | 16 | by_type.malformed_courtyard 16
Open-Source-Power-Supply_PowerSupply_PCB | pass | 1.0 | 12 | by_type.solder_mask_bridge 12
PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V | pass | 1.0 | 8 | by_type.solder_mask_bridge 8
Phased-Array-Microphone-using-FPGA_SateliteMicrophone | pass | 1.0 | 12 | by_type.solder_mask_bridge 12
RX5808_diversityModule | pass | 1.0 | 30 | by_type.solder_mask_bridge 30
Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2 | pass | 1.0 | 17 | by_type.courtyards_overlap 17, courtyards_overlap.fixed_fixed 17
anima_MotorDrive | dropped | 0.9921259842519685 | 0 | -
basic_esp_board_basic_esp_board | pass | 1.0 | 2 | by_type.malformed_courtyard 2
cat-trainer_teensy_base_pcb | pass | 1.0 | 1 | by_type.track_dangling 1
motor-3xdrv8833-hw_ver1 | pass | 1.0 | 4 | by_type.solder_mask_bridge 4

Boards per T3 kind: by_type.courtyards_overlap: 1; by_type.malformed_courtyard: 2; by_type.solder_mask_bridge: 8; by_type.track_dangling: 1; courtyards_overlap.fixed_fixed: 1.
DRC types at kicad-cli's report cap, per board: Open-Source-Power-Supply_PowerSupply_PCB: ["silk_over_copper"]; PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V: ["silk_over_copper"]; Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2: ["silk_over_copper"]; led_array_atmega8_led_array: ["silk_over_copper"]; motor-3xdrv8833-hw_ver1: ["silk_over_copper"]; ozinverter_ozinverterkicad: ["silk_over_copper"].

## Beside the A/A job
e6-aa-j1-20261010-094152 is the A/A job that STATUS.md gives CPUs 0-7,16-23 until about 14:40 (its own eval worktree); its heartbeat and rows were not read in this step. This run: foreground, CPUs 8-15,24-31, --jobs 4. CPU busy before the first call (runs/referee/cpu_load.py 4): job group 0.084 (1 CPU over 50%), this group 0.012. Highest 1-minute load at a row's write: 6.4 (whole machine).
Calls (date +%T before and after; boards scored): 10:30:54-10:31:04 (1); 10:31:31-10:31:57 (5); 10:32:04-10:33:08 (6); 10:33:11-10:34:54 (6); 10:34:57-10:35:38 (6); 10:35:41-10:39:43 (6); 10:39:45-10:40:40 (5); 10:40:49-10:41:41 (1 re-run).

## Context: the same references in an earlier check (another pin, one run; not a comparison)
{"run": "human-place-v1-check2a", "pin": {"name": "fr-keepout v19", "commit": "6263c98", "eval_commit": "55827e7", "budget_s": 300.0, "seed": 0}, "n": 2, "ids_same_as_this_run": false, "clean": 0, "T2_eq_1": 2, "boards_below_T2_1_here": {}}

## All boards (first run)
board | class | P0 | T0 | T1 | T2 | T3 | clean | router s
--- | --- | --- | --- | --- | --- | --- | --- | ---
1-Wire-Wing-pcb_1-Wire_Wing | pass | ok | ok | 0 | 1.0 | 11 | no | 61.894
16x12-bits-I2C_I2C_Servo | pass | ok | ok | 0 | 1.0 | 26 | no | 16.003
74Logic_SA_ADC_SA-ADC | pass | ok | ok | 0 | 1.0 | 96 | no | 238.232
APC_AtariPunkConsole | pass | ok | ok | 0 | 1.0 | 0 | yes | 7.679
AVR-ISP_level-shifter_AVR-ISP_level-shifter | pass | ok | ok | 0 | 1.0 | 0 | yes | 21.787
Amiga-A1012-PCB_Amiga-A1012 | pass | ok | ok | 0 | 1.0 | 0 | yes | 37.8
Arduino_Lipo_Storage_Discharger_Lipo_Storage_Discharger | pass | ok | ok | 0 | 1.0 | 0 | yes | 9.27
AzizLight_AzizLight | pass | ok | ok | 0 | 1.0 | 0 | yes | 13.895
Biscay_Blueeye_sipm-comp | pass | ok | ok | 0 | 1.0 | 0 | yes | 29.364
E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver | pass | ok | ok | 0 | 1.0 | 16 | no | 9.314
HellScribe_HellScribe | pass | ok | ok | 0 | 1.0 | 0 | yes | 12.705
IGN01A_IGN01A | pass | ok | ok | 0 | 1.0 | 0 | yes | 23.221
Open-Source-Power-Supply_PowerSupply_PCB | pass | ok | ok | 0 | 1.0 | 12 | no | 24.319
PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V | pass | ok | ok | 0 | 1.0 | 8 | no | 12.859
PWRmeter_PWMeter | pass | ok | ok | 0 | 1.0 | 0 | yes | 9.032
Phased-Array-Microphone-using-FPGA_SateliteMicrophone | pass | ok | ok | 0 | 1.0 | 12 | no | 7.43
QRPCard_QRPCard | pass | ok | ok | 0 | 1.0 | 0 | yes | 38.239
RX5808_diversityModule | pass | ok | ok | 0 | 1.0 | 30 | no | 50.343
SynthDrumTrigger_Synth_Drum_Trigger | pass | ok | ok | 0 | 1.0 | 0 | yes | 21.263
Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2 | pass | ok | ok | 0 | 1.0 | 17 | no | 14.272
WordClock_v2.0_WordClock_v2 | pass | ok | ok | 0 | 1.0 | 0 | yes | 8.738
a123-battery-integration_BCM | pass | ok | ok | 0 | 1.0 | 0 | yes | 18.084
anima_MotorDrive | dropped | ok | ok | 0 | 0.9921259842519685 | 0 | no | 60.884
basic_esp_board_basic_esp_board | pass | ok | ok | 0 | 1.0 | 2 | no | 12.658
boards_shift-register-demo-v2 | pass | ok | ok | 0 | 1.0 | 0 | yes | 8.383
boatcontrol_NonLatchingNO30A | pass | ok | ok | 0 | 1.0 | 0 | yes | 57.919
cat-trainer_teensy_base_pcb | pass | ok | ok | 0 | 1.0 | 1 | no | 82.681
kitspace_aquarius | pass | ok | ok | 0 | 1.0 | 0 | yes | 22.951
kitspace_led_driver | pass | ok | ok | 0 | 1.0 | 0 | yes | 13.804
led_array_atmega8_led_array | pass | ok | ok | 0 | 1.0 | 0 | yes | 11.845
motor-3xdrv8833-hw_ver1 | pass | ok | ok | 0 | 1.0 | 4 | no | 35.627
one-shift-register_one-shift-register | pass | ok | ok | 0 | 1.0 | 0 | yes | 9.385
ozinverter_ozinverterkicad | pass | ok | ok | 0 | 1.0 | 0 | yes | 9.795
rgb-led_rgb-led-v2 | pass | ok | ok | 0 | 1.0 | 0 | yes | 11.049
two-daisy-chained-shift-registers_two-shift-registers | pass | ok | ok | 0 | 1.0 | 0 | yes | 26.247
