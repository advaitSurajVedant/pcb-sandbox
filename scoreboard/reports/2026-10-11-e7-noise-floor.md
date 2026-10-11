# e7 noise floors: fr-keepout@v21, three composed runs (pcb-cead; release e7 step 3)

A measurement: no verdict on any version, no hidden-test run, scoreboard/champions.json not changed (the bar and the champion file: scoreboard/tools/rows_e7.py).
Evaluator e7; eval_commit of the 6 runs: fdd5eefafc985e75f08355fe89c331aff3835951 (release commit fdd5eef; the fresh runs' commit; the rows scored again were scored at the head in each summary's meta.composed); router commit f5d8428; seed 0, 300 s per board, one board at a time, CPUs 0-7,16-23 pinned; job e6-aa-j1-20261010-094152 (the routing of every row scored again) and e7-fresh-j1-20261011-083340 (the 2 fresh boards of dev-v2). Built from the composed rows by scoreboard/tools/noise_e7.py; files scoreboard/noise/e7-dev-v2.json and e7-dev-v1.json.
Spread = sample standard deviation of a board's T2 over the 3 runs. SE = sqrt(2 x sum of the boards' variances) / n, the SE of a difference of two single-run mean T2s. Floor = max(2.5 x SE, 0.005). The formula is the e5 one (scoreboard/tools/noise_e5.py), fixed before these rows were read.

## How the 3 runs are made

- Composed runs stand in for the 3 A/A runs by letter A of the pad-model request (comms/rfc/2026-10-11-pad-model-drill-offset.md, accepted 2026-10-11): composed run N = the rows of fresh run N on pcbench__prog-cc-100mA_prog-cc-100mA and pcbench__badge2016_Badge_init + on each of the other 54 dev-v2 boards the row of stored run fr-keepout@v21-e6-aaN scored again under e7; on dev-v1 all 97 rows are stored rows scored again. N was written down before the fresh job was launched (runs/referee/e7-fresh/numbering.json).
- eval/baselines/publish.status calls the 2-board fresh runs "informational (canary gate skipped or board subset)": no fresh run is a suite run by itself; only the composed runs are read here.
- On 54 of dev-v2's 56 boards and on all 97 dev-v1 boards the e7 floor is e6's routing scored again (no new routes); only 2 dev-v2 boards have fresh routes. The spread of a board scored again is the spread of the same three routed boards as under e6, read by the e7 scorer.
- E0 is met for the tier vector only: the re-score keeps each board's whole tier vector (tiers-full.json) and not KiCad's DRC JSON (pcb-37dp).

Checks replaced (rule R2 of the task):

- Job record of the run (status done, rc 0, router commit): a composed run has no job. Replaced by the records of the stored routing run and of the fresh run (both done, rc 0, router f5d8428, nothing censored; checked by compose_e7.py, carried in runs/referee/e7-step3/composed-record.json). Wall time, CPU time and load of a run are the stored routing run's.
- compare.aggregate of the rows = the run's stored summary aggregate: a composed summary's aggregate is computed by compose_e7.py from the same rows, so here the check cannot fail. Replaced, per row scored again, by its table.json row (exit 0, evaluator e7, cap 200, the three sha_ok flags true), the child's input and routed sha256 equal to the stored row's, and the child's tier vector equal to tiers-full.json on T0 to T5, clean_pass and flags; per fresh row by the fresh run's own results.jsonl row (evaluator e7, the stored row's input).
- eval_commit of each run = the release commit: the composed summary carries the fresh run's eval_commit. For the rows scored again it is replaced by the re-score table's head: eval/ there differs from fdd5eef in eval/RELEASES only and git status of eval/ was empty.
- Canary gate of the run: the composed summary carries the gate of fresh run N (the e7 scorer's gate); a re-score runs no gate of its own.
- cpu.json per board: not replaced. Each composed board folder links to the folder of the routing run that made the board, so CPU time, wall time, start, end and load are the routing's own (2026-10-10 for a row scored again, 2026-10-11 for a fresh row).

| suite | group | boards | mean T2 of the 3 runs | SE | 2.5 x SE | floor | SE from run means (check) | noisy | clean flips | censored |
|---|---|---|---|---|---|---|---|---|---|---|
| dev-v2 | real | 56 | 0.951232 | 0.002058 | 0.005145 | 0.005145 | 0.001922 | 14 | 3 | 0 |
| dev-v1 | real | 7 | 0.982871 | 0.000000 | 0.000000 | 0.005000 | 0.000000 | 0 | 0 | 0 |
| dev-v1 | synthetic | 90 | 1.000000 | 0.000000 | 0.000000 | 0.005000 | 0.000000 | 0 | 0 | 0 |

| suite | run | id | real mean T2 | real clean | synthetic mean T2 | synthetic clean | wall s | CPU s | censored | errors | T0 failures | at 300 s or over |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev-v2 | 1 | fr-keepout@v21-e7-c1 | 0.952637 | 16 of 56 | - | - | 4995.9 | 6897.2 | 0 | 0 | 0 | 0 |
| dev-v2 | 2 | fr-keepout@v21-e7-c2 | 0.949924 | 18 of 56 | - | - | 5026.2 | 6884.8 | 0 | 0 | 0 | 0 |
| dev-v2 | 3 | fr-keepout@v21-e7-c3 | 0.951134 | 18 of 56 | - | - | 5034.0 | 6867.5 | 0 | 0 | 0 | 0 |
| dev-v1 | 1 | fr-keepout@v21-e7-c1 | 0.982871 | 6 of 7 | 1.000000 | 90 of 90 | 1008.7 | 1074.0 | 0 | 0 | 0 | 0 |
| dev-v1 | 2 | fr-keepout@v21-e7-c2 | 0.982871 | 6 of 7 | 1.000000 | 90 of 90 | 997.3 | 1055.6 | 0 | 0 | 0 | 0 |
| dev-v1 | 3 | fr-keepout@v21-e7-c3 | 0.982871 | 6 of 7 | 1.000000 | 90 of 90 | 1004.9 | 1064.0 | 0 | 0 | 0 | 0 |

## Error rows and T0 failures (the evaluator's rule): 0

None in the 6 runs: step 3 is not held back by this rule.

## Noisy boards, dev-v2: 14 of 56

| board | group | T2 run 1 | run 2 | run 3 | spread | clean per run | wall s run 1 / 2 / 3 | CPU s run 1 / 2 / 3 | ran in the beside window of run |
|---|---|---|---|---|---|---|---|---|---|
| pcbench__NRC2016_usb_sio | real | 0.9036 | 0.8072 | 0.8193 | 0.0525 | nnn | 232.7 / 242.5 / 239.8 | 342.1 / 359.8 / 348.5 | - |
| pcbench__kitspace_dropbot-front-panel | real | 0.7707 | 0.6878 | 0.7610 | 0.0453 | nnn | 260.8 / 264.2 / 261.9 | 363.4 / 333.2 / 352.1 | 1 |
| pcbench__wavegen_waveform-generator | real | 0.8904 | 0.9110 | 0.8493 | 0.0314 | nnn | 222.1 / 191.4 / 262.2 | 319.9 / 281.8 / 333.2 | 2 |
| pcbench__deskbot_breakout | real | 0.9706 | 0.9706 | 1.0000 | 0.0170 | nny (flip) | 18.2 / 18.3 / 23.2 | 37.2 / 38.9 / 48.1 | 1, 3 |
| pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | real | 0.9787 | 1.0000 | 0.9787 | 0.0123 | nyn (flip) | 17.4 / 22.3 / 16.5 | 35.1 / 41.1 / 34.1 | 1, 3 |
| pcbench__srambo_1_srambo_1 | real | 0.8182 | 0.8030 | 0.8258 | 0.0116 | nnn | 261.2 / 262.3 / 261.6 | 331.5 / 334.2 / 332.2 | 2 |
| pcbench__4_digit_hex_display_4_digit_display | real | 0.9259 | 0.9259 | 0.9444 | 0.0107 | nnn | 264.3 / 261.0 / 264.3 | 366.5 / 359.7 / 363.3 | - |
| pcbench__kitspace_120-channel-test-board | real | 0.5261 | 0.5301 | 0.5422 | 0.0084 | nnn | 263.9 / 262.7 / 262.7 | 343.2 / 343.2 / 343.5 | 1, 3 |
| pcbench__ThinkerShield_ThinkerShield | real | 0.9733 | 0.9733 | 0.9600 | 0.0077 | nnn | 47.1 / 45.9 / 48.4 | 83.2 / 80.8 / 84.1 | 1 |
| pcbench__karabas-nano_karabas-nano-revB | real | 0.8989 | 0.8989 | 0.8923 | 0.0038 | nnn | 257.9 / 256.4 / 261.0 | 314.3 / 312.9 / 317.6 | 1, 3 |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | real | 0.9921 | 0.9948 | 0.9974 | 0.0026 | nnn | 255.3 / 255.5 / 248.8 | 327.1 / 327.5 / 324.3 | 1 |
| pcbench__kitspace_BalthazarKeyboard3-keycaps | real | 0.9842 | 0.9811 | 0.9811 | 0.0018 | nnn | 261.5 / 261.9 / 261.8 | 332.2 / 337.4 / 334.6 | 1, 3 |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | real | 0.9418 | 0.9391 | 0.9391 | 0.0016 | nnn | 257.1 / 257.0 / 257.2 | 387.4 / 371.5 / 376.3 | 1 |
| pcbench__cat-trainer_teensy_base_pcb | real | 1.0000 | 1.0000 | 1.0000 | 0.0000 | nyy (flip) | 65.3 / 61.1 / 69.3 | 124.8 / 119.6 / 118.0 | 1 |

## Noisy boards, dev-v1: 0 of 97

| board | group | T2 run 1 | run 2 | run 3 | spread | clean per run | wall s run 1 / 2 / 3 | CPU s run 1 / 2 / 3 | ran in the beside window of run |
|---|---|---|---|---|---|---|---|---|---|

## What ran beside each run (CPUs 8-15,24-31; the job had 0-7,16-23)

Times are those of the notes named, not measured by this script. No number above is changed for anything in this section: the floors come from all 3 runs.

Run 1, 10:08:00 to 10:41:41: routing by two cycle steps: the builder about 10:08 to 10:28:20 (9 boards, one at a time), then the Referee 10:30:54 to 10:41:41 (pcb-6wn step 1: 36 board runs, jobs 4, highest 1-minute load 6.4 on the whole machine). Source: bd notes on pcb-npg (Referee c20261010-092044 and later; lead PLAN c20261010-160200).
- dev-v2: 24 boards of run 1 ran in those minutes. Over these 24 boards, by run 1 / 2 / 3: mean T2 0.947500 / 0.944958 / 0.948167; clean 6 / 8 / 8; wall s 2151.3 / 2184.8 / 2148.2; CPU s 3045.7 / 3035.8 / 3009.1. Noisy: 10 of these 24, 4 of the other 32.
- dev-v2, RUN 1 AGAINST THE OTHER TWO on these 24 boards: run 1 differs from another run in T2 or clean status on 10; it alone differs (the other two agree) on 3: pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator (T2 0.9418 / 0.9391 / 0.9391, clean nnn); pcbench__cat-trainer_teensy_base_pcb (T2 1.0000 / 1.0000 / 1.0000, clean nyy); pcbench__kitspace_BalthazarKeyboard3-keycaps (T2 0.9842 / 0.9811 / 0.9811, clean nnn). On the same 24 boards, the count of boards where run 1 / 2 / 3 is the one that alone differs: 3 / 1 / 3.
- dev-v1: no board of run 1 ran in those minutes.

Run 2, 12:38:00 to 12:49:25: no routing: the Referee's grid packer on the 35 place-v1 boards twice, KiCad DRC on 27 boards, and pytest eval 12:46:35 to 12:49:25 (pcb-n03 step 2c-2a). Source: bd note on pcb-npg (Referee c20261010-122653).
- dev-v2: 3 boards of run 2 ran in those minutes. Over these 3 boards, by run 1 / 2 / 3: mean T2 0.903000 / 0.904667 / 0.891667; clean 1 / 1 / 1; wall s 540.8 / 523.9 / 579.9; CPU s 748.1 / 732.2 / 766.4. Noisy: 2 of these 3, 12 of the other 53.
- dev-v2, RUN 2 AGAINST THE OTHER TWO on these 3 boards: run 2 differs from another run in T2 or clean status on 2; it alone differs (the other two agree) on 0. On the same 3 boards, the count of boards where run 1 / 2 / 3 is the one that alone differs: 0 / 0 / 0.
- dev-v1: 27 boards of run 2 ran in those minutes. Over these 27 boards, by run 1 / 2 / 3: mean T2 1.000000 / 1.000000 / 1.000000; clean 27 / 27 / 27; wall s 150.6 / 151.8 / 153.6; CPU s 152.4 / 151.1 / 153.1. Noisy: 0 of these 27, 0 of the other 70.
- dev-v1, RUN 2 AGAINST THE OTHER TWO on these 27 boards: run 2 differs from another run in T2 or clean status on 0; it alone differs (the other two agree) on 0. On the same 27 boards, the count of boards where run 1 / 2 / 3 is the one that alone differs: 0 / 0 / 0.

Run 3, 13:39:53 to 13:50:53: no cycle step ran beside run 3. runs/state/load.tsv (first line 13:06:53, so run 3 only) has the other CPUs at 1 to 3 percent busy but for its line of 13:50:53: CPU 11 at 8 percent and CPU 27 at 22 percent over the 11 minutes before it; cause not checked. Source: runs/state/load.tsv lines 13:39:53 and 13:50:53; lead REVIEW c20261010-144258.
- dev-v2: 8 boards of run 3 ran in those minutes. Over these 8 boards, by run 1 / 2 / 3: mean T2 0.919875 / 0.922625 / 0.924250; clean 2 / 3 / 3; wall s 861.4 / 863.2 / 866.5; CPU s 1152.6 / 1158.7 / 1162.9. Noisy: 5 of these 8, 9 of the other 48.
- dev-v2, RUN 3 AGAINST THE OTHER TWO on these 8 boards: run 3 differs from another run in T2 or clean status on 5; it alone differs (the other two agree) on 2: pcbench__deskbot_breakout (T2 0.9706 / 0.9706 / 1.0000, clean nny); pcbench__karabas-nano_karabas-nano-revB (T2 0.8989 / 0.8989 / 0.8923, clean nnn). On the same 8 boards, the count of boards where run 1 / 2 / 3 is the one that alone differs: 1 / 1 / 2.
- dev-v1: no board of run 3 ran in those minutes.

## Load window inside aa2

dev-v2, run 2 (about 11:45 to 12:05 on 2026-10-10; by the lead's notes no cycle step ran then; cause not found). Window boards, by the rule fixed in pcb-y6d before this table was read: the 1-minute load at the board's start or at its end in run 2 (cpu.json load_start[0], load_end[0]) is above 6: 21 of 56 boards (19 by the start value alone), listed in the order they ran. No number outside this section is changed by it: the floors come from all 3 runs.

| board | T2 run 1 / 2 / 3 | clean | wall s 1 / 2 / 3 | CPU s 1 / 2 / 3 | CPU s per wall s 1 / 2 / 3 | run 2 load at start | at end | run 2 row within 10 s of 300 s (its runtime_s) |
|---|---|---|---|---|---|---|---|---|
| pcbench__NRC2016_usb_sio | 0.9036 / 0.8072 / 0.8193 | nnn | 232.7 / 242.5 / 239.8 | 342.1 / 359.8 / 348.5 | 1.47 / 1.48 / 1.45 | 1.76 | 6.67 | no (242.5) |
| pcbench__Neptune-Hardware_DataAcquisitionBoard | 1.0000 / 1.0000 / 1.0000 | yyy | 5.9 / 6.2 / 6.2 | 8.1 / 8.2 / 8.4 | 1.36 / 1.33 / 1.36 | 6.67 | 6.86 | no (6.2) |
| pcbench__NiMH-Charger_NiMH_Charger | 1.0000 / 1.0000 / 1.0000 | nnn | 6.7 / 6.6 / 6.6 | 11.1 / 11.6 / 12.5 | 1.67 / 1.75 / 1.88 | 6.86 | 5.96 | no (6.7) |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | 0.9921 / 0.9948 / 0.9974 | nnn | 255.3 / 255.5 / 248.8 | 327.1 / 327.5 / 324.3 | 1.28 / 1.28 / 1.30 | 5.96 | 59.60 | no (255.5) |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | 0.9418 / 0.9391 / 0.9391 | nnn | 257.1 / 257.0 / 257.2 | 387.4 / 371.5 / 376.3 | 1.51 / 1.45 / 1.46 | 62.27 | 9.59 | no (257.0) |
| pcbench__PCB_serie_led_strip | 1.0000 / 1.0000 / 1.0000 | yyy | 5.7 / 7.1 / 5.6 | 5.5 / 6.2 / 5.1 | 0.97 / 0.88 / 0.91 | 14.04 | 14.04 | no (7.1) |
| pcbench__RASPMINI_RASPmini | 1.0000 / 1.0000 / 1.0000 | nnn | 7.3 / 8.1 / 7.3 | 15.8 / 20.0 / 16.0 | 2.17 / 2.48 / 2.19 | 14.04 | 13.03 | no (8.1) |
| pcbench__SynthDrumTrigger_Synth_Drum_Trigger | 1.0000 / 1.0000 / 1.0000 | yyy | 18.1 / 16.2 / 14.5 | 32.0 / 29.7 / 26.5 | 1.77 / 1.83 / 1.83 | 13.03 | 11.78 | no (16.3) |
| pcbench__ThinkerShield_ThinkerShield | 0.9733 / 0.9733 / 0.9600 | nnn | 47.1 / 45.9 / 48.4 | 83.2 / 80.8 / 84.1 | 1.77 / 1.76 / 1.74 | 11.23 | 7.20 | no (45.9) |
| pcbench__Thremal-Printer_thermal_printer | 1.0000 / 1.0000 / 1.0000 | yyy | 7.4 / 7.3 / 7.3 | 15.6 / 14.5 / 14.6 | 2.11 / 1.99 / 2.00 | 7.20 | 7.18 | no (7.3) |
| pcbench__USBtin_USBtin | 1.0000 / 1.0000 / 1.0000 | nnn | 19.1 / 28.0 / 19.4 | 30.6 / 42.8 / 34.0 | 1.61 / 1.53 / 1.75 | 6.77 | 32.54 | no (28.0) |
| pcbench__beast-phat_beast-phat | 1.0000 / 1.0000 / 1.0000 | yyy | 7.0 / 11.9 / 6.8 | 14.6 / 19.7 / 13.5 | 2.10 / 1.66 / 1.97 | 46.09 | 47.97 | no (12.0) |
| pcbench__bypass_crossmix_bypass_crossmix | 1.0000 / 1.0000 / 1.0000 | nnn | 43.5 / 63.6 / 40.7 | 88.1 / 111.0 / 81.7 | 2.02 / 1.75 / 2.01 | 47.97 | 45.23 | no (63.7) |
| pcbench__cat-trainer_teensy_base_pcb | 1.0000 / 1.0000 / 1.0000 | nyy | 65.3 / 61.1 / 69.3 | 124.8 / 119.6 / 118.0 | 1.91 / 1.96 / 1.70 | 45.23 | 20.52 | no (61.1) |
| pcbench__cobwebb-junction-box_CobwebbJunctionBox | 1.0000 / 1.0000 / 1.0000 | yyy | 6.2 / 6.2 / 6.1 | 7.5 / 7.7 / 7.3 | 1.22 / 1.24 / 1.19 | 20.52 | 18.11 | no (6.3) |
| pcbench__deskbot_breakout | 0.9706 / 0.9706 / 1.0000 | nny | 18.2 / 18.3 / 23.2 | 37.2 / 38.9 / 48.1 | 2.04 / 2.12 / 2.08 | 18.11 | 15.36 | no (18.3) |
| pcbench__esp-leipa_esp-12 | 1.0000 / 1.0000 / 1.0000 | nnn | 26.6 / 25.9 / 25.8 | 57.1 / 55.2 / 53.5 | 2.15 / 2.13 / 2.07 | 14.45 | 10.53 | no (26.0) |
| pcbench__f.60_keyboard | 1.0000 / 1.0000 / 1.0000 | yyy | 9.9 / 9.4 / 9.3 | 26.2 / 22.4 / 24.2 | 2.64 / 2.40 / 2.59 | 10.53 | 9.81 | no (9.4) |
| pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | 0.9787 / 1.0000 / 0.9787 | nyn | 17.4 / 22.3 / 16.5 | 35.1 / 41.1 / 34.1 | 2.02 / 1.84 / 2.07 | 9.81 | 7.33 | no (22.4) |
| pcbench__karabas-nano_karabas-nano-revB | 0.8989 / 0.8989 / 0.8923 | nnn | 257.9 / 256.4 / 261.0 | 314.3 / 312.9 / 317.6 | 1.22 / 1.22 / 1.22 | 7.33 | 1.46 | no (256.5) |
| pcbench__pwm-2420-lus_pwm-2420-lus | 0.9810 / 0.9810 / 0.9810 | nnn | 249.5 / 257.8 / 254.6 | 323.9 / 329.9 / 329.8 | 1.30 / 1.28 / 1.29 | 6.80 | 1.42 | no (257.9) |

- a. Boards where one run alone differs in T2 or clean status and the other two agree, run 1 / 2 / 3: 2 / 1 / 3. Run 2 alone: pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (T2 0.9787 / 1.0000 / 0.9787, clean nyn).
- b. Mean T2 of the 21 window boards, run 1 / 2 / 3: 0.982861 / 0.979277 / 0.979417. Run 2 against the mean of the other two: 0.001862; the other two apart: 0.003444. For scale only: the SE of a difference of two runs' means on these 21 boards is 0.003857; their wall s 1563.7 / 1613.3 / 1574.5, CPU s 2287.2 / 2331.0 / 2278.0.
- c. Window boards whose run 2 row is within 10 s of the 300 s budget: 0. Log keys (candidate.log, per run): fr_final.unrouted, legalize.passes, len(reroute.rounds), fallback.tried, fallback.added, fallback.after[1] (reroute.after[1] where the log has no fallback), fallback.end_left_s, total_s. Less work = more connections left before the cleanup than in both other runs, or fewer reroute rounds than in both without fewer connections left than both.
- c, wider list (the Referee's addition, fixed before the rows were read; the router stops by itself before the budget: total_s + fallback.end_left_s is 275.0 / 275.1 s, lowest and highest, in the logs read here): run 2 row within 60 s of the budget: 5 boards, 5 beyond those above. Boards with less work than both other runs, run 1 / 2 / 3: 1 / 2 / 0.
  - pcbench__NRC2016_usb_sio: CPU s per wall s 1.47 / 1.48 / 1.45; unrouted after pass 1 3 / 3 / 3; legalize passes 3 / 3 / 3; reroute rounds 3 / 3 / 3; fallback tried 33 / 36 / 35, added 32 / 36 / 35; connections left before the cleanup 8 / 16 / 15; end_left_s 42.3 / 32.6 / 35.3; less work than both other runs, run 1 / 2 / 3: nyn
  - pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield: CPU s per wall s 1.28 / 1.28 / 1.30; unrouted after pass 1 3 / 3 / 3; legalize passes 3 / 3 / 3; reroute rounds 2 / 2 / 2; fallback tried 3 / 2 / 2, added 0 / 0 / 2; connections left before the cleanup 3 / 2 / 1; end_left_s 19.8 / 19.6 / 26.3; less work than both other runs, run 1 / 2 / 3: ynn
  - pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator: CPU s per wall s 1.51 / 1.45 / 1.46; unrouted after pass 1 1 / 1 / 1; legalize passes 3 / 3 / 3; reroute rounds 3 / 2 / 3; fallback tried 8 / 8 / 8, added 8 / 8 / 8; connections left before the cleanup 21 / 22 / 22; end_left_s 18.0 / 18.2 / 17.9; less work than both other runs, run 1 / 2 / 3: nyn
  - pcbench__karabas-nano_karabas-nano-revB: CPU s per wall s 1.22 / 1.22 / 1.22; unrouted after pass 1 63 / 63 / 67; legalize passes 1 / 1 / 1; reroute rounds - / - / -; fallback tried 8 / 8 / 16, added 8 / 8 / 8; connections left before the cleanup 62 / 62 / 66; end_left_s 17.2 / 18.7 / 14.0; less work than both other runs, run 1 / 2 / 3: ---
  - pcbench__pwm-2420-lus_pwm-2420-lus: CPU s per wall s 1.30 / 1.28 / 1.29; unrouted after pass 1 13 / 13 / 13; legalize passes 1 / 1 / 1; reroute rounds 1 / 1 / 1; fallback tried 11 / 11 / 11, added 7 / 7 / 7; connections left before the cleanup 5 / 5 / 5; end_left_s 25.6 / 17.2 / 20.4; less work than both other runs, run 1 / 2 / 3: nnn
- d. SE and floor of dev-v2 real from runs 1 and 3 alone (from the 6-decimal T2 values of the noise file): 0.001846 and 0.005000; published from the 3 runs: 0.002058 and 0.005145. Informational: the published floor is not changed.

READING S (S and D as pcb-y6d defines them). a holds: run 2 alone differs on 1 boards, another run on at most 3. b holds (as written down before the numbers were read: run 2's mean is no further from the mean of the other two than those two are apart). c holds: 0 of 0 boards at the budget have less work in run 2 than in both other runs (a missing counter counts as less). So: run 2 (aa2) stays; the published floor stands.
With c read on the wider list of 5 boards instead: D. Less work in run 2 than in both other runs: pcbench__NRC2016_usb_sio, pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator. A counter missing in a log, so not compared: pcbench__karabas-nano_karabas-nano-revB. The same test names run 1 / 2 / 3 on 1 / 2 / 0 of these boards.

## Notes

- dev-v2 real: 2.5 x SE = 0.005145, so the floor is 0.005145. pcbench__NRC2016_usb_sio carries 42 percent of the variance; with no spread on it the SE would be 0.001574. One run against the mean of the 3 runs has SE 0.001680 (informational; the floor uses the two-single-run SE).
- dev-v2 machine load (5-minute average at the start and end of each run; the job had 16 pinned CPUs): run 1 1.04 to 1.76; run 2 1.43 to 1.54; run 3 1.28 to 1.82. Censored rows (killed at the wall cap): 0; rows at or over 300 s: 0. No run is dropped for load. This line used only those two 5-minute values per run. Per board, the 1-minute load at its start and at its end (cpu.json load_start[0], load_end[0]) was at most 5.81 / 62.27 / 2.64 in run 1 / 2 / 3, and 0 / 21 / 0 boards started or ended above 6 (section Load window inside aa2).
- dev-v2 KiCad DRC report cap reached on 13 boards (boards per type in run 1: lib_footprint_issues 6, silk_over_copper 8, silk_overlap 1, solder_mask_bridge 2, text_height 1); the same types in every run: yes. Unconnected, short, clearance or crossing types capped: none (so T1, T2 and the floors are not affected). Capped types counted as errors: solder_mask_bridge on 2 boards, where T3 is a lower bound.
- dev-v2 under e5 with fr-keepout@v16 (another version and release: shown, not compared): real SE 0.001667, floor 0.005000, 16 noisy.
- dev-v1 real: no board moved; 2.5 x SE = 0, so the floor is the 0.005 minimum.
- dev-v1 synthetic: no board moved; 2.5 x SE = 0, so the floor is the 0.005 minimum.
- dev-v1 machine load (5-minute average at the start and end of each run; the job had 16 pinned CPUs): run 1 1.76 to 1.43; run 2 1.54 to 1.28; run 3 1.82 to 1.45. Censored rows (killed at the wall cap): 0; rows at or over 300 s: 0. No run is dropped for load. This line used only those two 5-minute values per run. Per board, the 1-minute load at its start and at its end (cpu.json load_start[0], load_end[0]) was at most 2.25 / 2.54 / 2.19 in run 1 / 2 / 3, and 0 / 0 / 0 boards started or ended above 6.
- dev-v1 KiCad DRC report cap reached on 1 boards (boards per type in run 1: lib_footprint_issues 1); the same types in every run: yes. Unconnected, short, clearance or crossing types capped: none (so T1, T2 and the floors are not affected). Capped types counted as errors: none on 0 boards, where T3 is a lower bound.
- dev-v1 under e5 with fr-keepout@v16 (another version and release: shown, not compared): real SE 0.000000, floor 0.005000, 0 noisy; synthetic SE 0.000648, floor 0.005000, 1 noisy.
- Checks over the 6 runs: each run's rows give its stored summary aggregate through eval/compare.aggregate (n, mean_T2, clean_pass_rate, T0_failures, total_T1) and each board's T2 and clean status through eval/compare.board_value; canary gate flagged 126 of 126; T0 failures 0, shorts 0, error rows 0, censored 0, boards at or over 300 s 0, boards without cpu.json 0.
- E0: board folders with a kept KiCad DRC JSON: 0 of 459. The runs keep each board's routed file and tier vector (results.jsonl); the DRC JSON is not kept (open since e5, pcb-eur).
- Not in this report: the champion rows (bar), the reference rows under e7 and scoreboard/champions.json (scoreboard/tools/rows_e7.py); any candidate's verdict.
