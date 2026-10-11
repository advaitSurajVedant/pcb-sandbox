# joint-search@v1 under e6: gate 1 reading (pcb-axx step 2)

GATE 1 VERDICT: PASS
e6 rows at cce1b7c, read while eval/VERSION = e7
counts as the gate 1 result under 6A or 6B once the release's name is in the tree; void under 6C (the job runs again)

Status as the tool prints it from the main tree, both suites: e6 (line replaced 2026-10-10, pcb-0dp step 2; it read "informational (evaluator differs from eval/VERSION)" while eval/VERSION was e7; e6 again since f2afd0b)
The lead decides the gate at a REVIEW after the release-name letter. No line_gain, no rule A, no hidden test
(the line has no best yet; gate 1 compares with no bar).

Candidate joint-search@v1, router 82570db, evaluator e6 at cce1b7cd, job joint-search-v1-e6-20261010-145554,
CPUs 0-7,16-23, one run per suite, seed 0: dev-v2 14:55:54 to 16:28:02, dev 16:28:02 to 16:45:47, rc 0 twice,
censored none. Rule (fixed in the bead before the rows): PASS = every dev-v2 and dev board has a row with T0 ok
and T1 = 0, after the re-run rule.

## Load list (read first)
Rule: s0/cpu.json load_start[0] or load_end[0] above 6. dev-v2: 6 boards; dev: 0 boards.

| board | started | wall_s | cpu_s | cpu_s / wall_s | load at start | load at end | class |
|---|---|---|---|---|---|---|---|
| nunchuk_rf_hw_NunchukRF_V3 | 16:07:14 | 201.125 | 319.441 | 1.588 | 1.19 | 44.06 | neither |
| ponchoeduciaaiot_ponchoeduciaaiot | 16:10:37 | 40.31 | 71.02 | 1.762 | 44.06 | 52.61 | neither |
| prog-cc-100mA_prog-cc-100mA | 16:11:19 | 135.086 | 263.829 | 1.953 | 52.61 | 18.72 | neither |
| pwm-2420-lus_pwm-2420-lus | 16:13:35 | 262.85 | 323.453 | 1.231 | 18.72 | 20.02 | neither |
| rotorcontrol_nanomount | 16:17:59 | 7.301 | 11.396 | 1.561 | 20.02 | 17.33 | neither |
| srambo_1_srambo_1 | 16:18:07 | 261.594 | 333.191 | 1.274 | 17.33 | 1.78 | neither |

All six started between 16:07:14 and 16:18:07, in or just before the second window (about 16:08 to 16:18).
The two boards whose folders opened in the first window (15:54:46 to 15:57:20) are not on the list by the rule:
- kitspace_RPi_shield: started 15:54:52, wall_s 25.512, cpu_s 38.206, cpu_s / wall_s 1.498, load 1.38 at start and 1.41 at end, class neither
- kitspace_dropbot-front-panel: started 15:55:19, wall_s 260.218, cpu_s 350.188, cpu_s / wall_s 1.346, load 1.41 at start and 3.12 at end, class neither

## Rows
| suite | rows | T0 fails | boards with T1 above 0 | error rows | mean T2 | T2 = 1 | clean |
|---|---|---|---|---|---|---|---|
| dev-v2 | 56 | 0 | 0 | 0 | 0.951597 | 36 | 18 |
| dev | 97 | 0 | 0 | 0 | 0.998764 | 96 | 96 |

dev-v2 = the 56 real boards; its mean T2 is the line's first best once the rows count. dev (dev-v1): 7 real boards, mean T2 0.982871; 90 synthetic boards, mean T2 1.0.
Mean T2 is over rows with a T2 value (all rows here). Re-run rule: it selected no board (no T0 or T1 failure,
no error row), so no board is "1 of 2", no pinned tree was made and no -rr run exists.
Checks: rows = manifest boards on both suites (56 of 56, 97 of 97, same names, no board twice); the stored
routed file's sha256 equals the row's on 153 of 153; every row says evaluator e6; both run metas say
eval_commit cce1b7cd, canary gate 20 of 20, no board subset.
Reports that hit kicad-cli's cap per type (T3 is a lower bound there; no capped type is a short): dev-v2 13 boards, dev 1 board (names and types in the JSON).

## Machine
- At launch (step 1 note): uptime 14:55:49 load 0.46 0.57 0.89; /proc/pressure/cpu some avg10=0.00 avg60=0.00 avg300=0.00 total=13548101317
- At this report (17:15:11): load 0.23 0.35 0.83; /proc/pressure/cpu some avg10=0.00 avg60=0.01 avg300=0.00 total=13656879832
- runs/state/load.tsv over the job: 15:50:53 load1 2.28; 16:01:53 load1 1.87 (machine 10.9% busy); 16:12:34 load1 42.11, load5 25.47; 16:22:53 load1 2.20, load5 11.05; 16:33:53 load1 1.10; 16:44:53 load1 1.31

## Time
- dev-v2, 5 longest wall_s: 4_digit_hex_display_4_digit_display 264.376, pwm-2420-lus_pwm-2420-lus 262.85, kitspace_120-channel-test-board 262.256, wavegen_waveform-generator 261.595, srambo_1_srambo_1 261.594
- dev-v2, wall_s of 265 s or more: 0 boards
- dev, 5 longest wall_s: LibreSolar__bms-c1__bms-c1__6e9938 255.73, scottbez1__splitflap__chainlinkBuddyTDisplay__09c071 24.43, scottbez1__smartknob__view_screen__b865c8 22.398, opulo-inc__lumenpnp__pi-interface__548176 21.8, synth-L2-1 13.088
- dev, wall_s of 265 s or more: 0 boards

## What the loop did (s0/candidate.log)
- dev-v2: final_is_state0 true on 51 of 56; sets_planned 0 on 33; no sets_planned field on 15; 1 or more kept moves on 5; 1 or more moves tried on 8.
  5 largest state0_s: 4_digit_hex_display_4_digit_display 264.3, pwm-2420-lus_pwm-2420-lus 262.8, kitspace_120-channel-test-board 262.2, srambo_1_srambo_1 261.6, wavegen_waveform-generator 261.6
- dev: final_is_state0 true on 97 of 97; sets_planned 0 on 96; no sets_planned field on 1; 1 or more kept moves on 0; 1 or more moves tried on 0.
  5 largest state0_s: LibreSolar__bms-c1__bms-c1__6e9938 255.7, scottbez1__splitflap__chainlinkBuddyTDisplay__09c071 23.8, scottbez1__smartknob__view_screen__b865c8 21.8, opulo-inc__lumenpnp__pi-interface__548176 21.3, synth-L2-1 12.6
- dev-v2 boards with a move (sets planned, moves tried, kept moves, state0_s, total_s, T2):
  - ThinkerShield_ThinkerShield: 12, 8, 1, 56.0, 170.98, 0.9867
  - deskbot_breakout: 2, 2, 1, 18.0, 33.8, 1.0
  - hm-mod-rpi-rtc_hm-mod-rpi-rtc: 4, 4, 0, 16.5, 47.17, 0.9787
  - kitspace_RPi_shield: 2, 2, 0, 12.7, 25.48, 0.9545
  - kitspace_flypi: 4, 4, 1, 35.4, 135.04, 1.0
  - mearm-base-pcb_ServoPCB: 3, 3, 1, 24.5, 59.98, 0.5714
  - nunchuk_rf_hw_NunchukRF_V3: 26, 2, 0, 134.4, 201.08, 0.951
  - prog-cc-100mA_prog-cc-100mA: 9, 9, 1, 49.1, 135.03, 0.9848
- dev-v2 boards with no sets_planned field (15; state0_s 212.1 to 264.3): 4_digit_hex_display_4_digit_display, 74Logic_SA_ADC_SA-ADC, Aleste-520EX_aleste, Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4, NRC2016_usb_sio, OpenHardwareExG_Shield_OpenHardwareExG_Shield, P8000_WDC_Emulator_P8000_WDC_Emulator, karabas-nano_karabas-nano-revB, kitspace_120-channel-test-board, kitspace_BalthazarKeyboard3-keycaps, kitspace_PSLab, kitspace_dropbot-front-panel, pwm-2420-lus_pwm-2420-lus, srambo_1_srambo_1, wavegen_waveform-generator
- dev: the one board with no sets_planned field is LibreSolar__bms-c1__bms-c1__6e9938.
- Full name lists: the JSON, key loop.

## dev-v2 boards whose T2 differs from v21's three e6 A/A rows (no verdict, one run)
15 boards differ from the mean of v21's rows: 8 above, 7 below. No cause is given for any difference.

| board | joint-search T2 | v21 mean T2 | difference | v21 spread (SD) | kept moves | on load list | named as |
|---|---|---|---|---|---|---|---|
| pwm-2420-lus_pwm-2420-lus | 0.962 | 0.981 | -0.019 | 0.0 | 0 | yes | below v21's mean and on the load list |
| kitspace_120-channel-test-board | 0.5181 | 0.5328 | -0.0147 | 0.0068 | 0 | no | below v21's mean and v21's spread above 0 |
| srambo_1_srambo_1 | 0.803 | 0.8157 | -0.0126 | 0.0094 | 0 | yes | below v21's mean and on the load list; below v21's mean and v21's spread above 0 |
| NRC2016_usb_sio | 0.8313 | 0.8434 | -0.012 | 0.0429 | 0 | no | below v21's mean and v21's spread above 0 |
| hm-mod-rpi-rtc_hm-mod-rpi-rtc | 0.9787 | 0.9858 | -0.0071 | 0.01 | 0 | no | below v21's mean and v21's spread above 0 |
| kitspace_BalthazarKeyboard3-keycaps | 0.9779 | 0.9821 | -0.0042 | 0.0015 | 0 | no | below v21's mean and v21's spread above 0 |
| karabas-nano_karabas-nano-revB | 0.894 | 0.8967 | -0.0027 | 0.0031 | 0 | no | below v21's mean and v21's spread above 0 |
| P8000_WDC_Emulator_P8000_WDC_Emulator | 0.9418 | 0.94 | 0.0018 | 0.0013 | 0 | no |  |
| OpenHardwareExG_Shield_OpenHardwareExG_Shield | 0.9974 | 0.9948 | 0.0026 | 0.0021 | 0 | no |  |
| 4_digit_hex_display_4_digit_display | 0.9352 | 0.9321 | 0.0031 | 0.0087 | 0 | no |  |
| kitspace_flypi | 1.0 | 0.9912 | 0.0088 | 0.0 | 1 | no |  |
| wavegen_waveform-generator | 0.8973 | 0.8836 | 0.0137 | 0.0256 | 0 | no |  |
| ThinkerShield_ThinkerShield | 0.9867 | 0.9689 | 0.0178 | 0.0063 | 1 | no |  |
| deskbot_breakout | 1.0 | 0.9804 | 0.0196 | 0.0139 | 1 | no |  |
| kitspace_dropbot-front-panel | 0.7805 | 0.7398 | 0.0407 | 0.037 | 0 | no |  |

## E0
Each board's KiCad DRC JSON (the stored routed board, rules from its input, the evaluator's severity policy;
eval/drc.py and eval/metrics.py are byte-equal at cce1b7c and HEAD) is in
runs/eval/joint-search@v1-e6/e0/<suite>/<board>.drc.json, with the tier vectors in e0/index.json: 56 and 97 files, 0 DRC failures. On 153 of 153 this second DRC
call counts 0 shorts and the row's T3 number of errors.

## Not done, not checked
- no board was routed or scored again in this step: every T value is the job's stored row
- the router commit is named by the job record and the launch-time byte check, not by the rows
- no cause is given for any T2 difference or for the load windows
- sets_planned is absent from 15 dev-v2 logs and 1 dev log: the log gives no reason field
