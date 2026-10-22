# line_gain: fr-keepout@v40 (e11, runs 1-3) vs the line's best fr-keepout@v37 (e10, runs 1-3) (dev-v2-rs2; e11 candidate runs, e10 bar runs; 3 runs each)

Verdict: **no** (program.md gain rule (Plateau and pivot rules), 3 candidate runs against the bar's 3 runs, flippers count nothing: lost 1 of the 43 boards clean in every bar run (pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4); clean in every run 45 vs 43 (gained 1, large 1; flippers clean in every candidate run 2, not counted), lost 1, T0/T1 added 0, mean T2 +0.000301).

| | small | medium | large | clean in every run | mean T2 |
|---|---|---|---|---|---|
| fr-keepout@v37 (e10, runs 1-3) (bar) | 25 | 10 | 8 | 43 of 56 | 0.9822 (mean of 3) |
| fr-keepout@v40 (e11, runs 1-3) | 26 | 11 | 8 | 45 of 56 | 0.9825 (mean of 3) |

Clean per run: bar [44, 44, 44], candidate [45, 45, 45]; candidate mean T2 per run [0.983084, 0.981199, 0.98326]; change +0.000301 (floor -0.005).
Gained (1): pcbench__mppt-2420-hc_mppt-2420-hc. Bar flippers (count nothing): pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__wavegen_waveform-generator; clean in every candidate run: pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__wavegen_waveform-generator.
Lost (1): pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 (large).
T0/T1 failures added: none. Censored (time cap) per candidate run: [0, 0, 0]; cap-flagged DRC reports per run: [0, 0, 0].

Lost boards, per candidate run (clean, opens, counted errors, status):

- pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 (large): False, 3, 1, ok; False, 3, 1, ok; False, 3, 0, ok

Boards clean in some candidate runs, not all (per run: clean, opens, counted errors, status):

- none

Added pours per candidate run (board: added/passing the pour rule, flag):

- r1: pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator 2/2, pcbench__kitspace_BalthazarKeyboard3-keycaps 1/1, pcbench__kitspace_PSLab 1/1, pcbench__mppt-2420-hc_mppt-2420-hc 1/1, pcbench__ponchoeduciaaiot_ponchoeduciaaiot 1/1
- r2: pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield 1/1, pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator 2/2 FLAG, pcbench__kitspace_BalthazarKeyboard3-keycaps 1/1, pcbench__kitspace_PSLab 2/2, pcbench__mppt-2420-hc_mppt-2420-hc 1/1, pcbench__ponchoeduciaaiot_ponchoeduciaaiot 1/1
- r3: pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield 1/1, pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator 2/2, pcbench__kitspace_BalthazarKeyboard3-keycaps 1/1, pcbench__kitspace_PSLab 2/2, pcbench__mppt-2420-hc_mppt-2420-hc 1/1, pcbench__ponchoeduciaaiot_ponchoeduciaaiot 1/1

Runs: bar1 fr-keepout@v37-e10-r1; bar2 fr-keepout@v37-e10-r2; bar3 fr-keepout@v37-e10-r3; cand1 fr-keepout@v40-e11-r1; cand2 fr-keepout@v40-e11-r2; cand3 fr-keepout@v40-e11-r3.

line_gain: no, rule: program.md gain rule (Plateau and pivot rules), 3 candidate runs against the bar's 3 runs, flippers count nothing: lost 1 of the 43 boards clean in every bar run (pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4); clean in every run 45 vs 43 (gained 1, large 1; flippers clean in every candidate run 2, not counted), lost 1, T0/T1 added 0, mean T2 +0.000301, vs: fr-keepout@v37 (e10, runs 1-3)

Rules: scoreboard/tools/gain_e11.py docstring. Rows sha256, records, per-board facts: the .json beside.

Reader: runs/referee/pcb-16b5/gain_v40_e12stage.py ran the frozen gain_e11.py with the main-tree guard read also passing on e11_tree_rule.only_e12_stage (e12's staged files in the main tree, pcb-932l; the frozen tool stopped on that alone). Each run's own tree check is unchanged. No rule changed.
