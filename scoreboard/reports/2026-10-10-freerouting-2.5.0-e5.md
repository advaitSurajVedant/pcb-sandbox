# Plain Freerouting 2.5.0 against plain 2.4.1 on dev-v2, evaluator e5 (2026-10-10, pcb-14j step 2)

Referee, release e5 at 55827e7. Stored runs only, nothing routed in this step. 2.5.0: 2 runs (freerouting-2.5.0-e5-r1, freerouting-2.5.0-e5-r2; job record runs/referee/e5-aa/job3-record.json), 56 rows each, 0 censored. 2.4.1: ONE run (freerouting-2.4.1-e5-aa1), so it has no spread of its own; thresholds use each board's v16 spread from the e5 bar. Generator: scoreboard/tools/fr250_e5.py (the definitions were fixed in its docstring before any 2.5.0 row was read). Data: scoreboard/reports/2026-10-10-freerouting-2.5.0-e5.json. Baseline rows: scoreboard/baselines/freerouting-2.5.0-e5-r1-dev-v2.json, scoreboard/baselines/freerouting-2.5.0-e5-r2-dev-v2.json.

## Verdict

**NO: by the program.md Gain rules on the 56 real boards, plain Freerouting 2.5.0 is not better than plain 2.4.1 under KiCad DRC (deciding rule: no Gain rule met).** Mean T2 0.84593 (per board the mean of 2 runs; run 1 0.84580, run 2 0.84606) against 0.87260 (one run): -0.02667, needed 0.01000 (floor 0.005); paired bootstrap 95% interval of the per-board difference [-0.06211, +0.01838]. Past max(.03, 3 x v16 spread): 10 boards up, 24 down. Clean boards: 5 and 5 of 56 against 10; 1 newly clean in both runs, 6 no longer clean. T0 failures: [0, 0] against 1 (new: 0, fixed: 1). Shorts (total T1): [0, 0] against 15; boards with new shorts: 0. Rows at or over the 300 s budget: [0, 0] against 0. Without the 1 board(s) that have an error row in either version (arithmetic only): 0.84476 against 0.88847 (-0.04371). The synthetic guard is not measured: dev-v2 has no synthetic boards and 2.5.0 has no e5 run on dev-v1. Freerouting 2.5.0 was developed on the PCBench boards, the hidden test included, and all 56 dev-v2 boards are PCBench boards: a yes here proves less than it would for a router that never saw them.

Referee reading (written after the numbers; the decision is the lead's). The Freerouting 2.5.0 check says no switch: on dev-v2 plain 2.5.0 does not meet program.md's condition "better under KiCad DRC". It completes less legal copper on 24 boards and more on 10. Its mean deficit is understated by the Horticulture board, where 2.4.1's 0 is an evaluator error row (pcb-bmg) and not a routing result: without that board the difference is -0.04371 with a paired 95% interval of [-0.06750, -0.02021] (arithmetic only), while with it the interval includes 0. 6 boards that 2.4.1 routes clean are not clean on 2.5.0 and 1 becomes clean; mean KiCad DRC errors per board (T3, a lower bound on capped boards) are 124.9 and 124.6 against 64.1. What 2.5.0 does better: no shorts (2.4.1 has 15, on Aleste-520EX and tiny-8088; on tiny-8088 2.5.0's T2 is 0.158 lower), no error row, 4 boards up by 0.10 or more in both runs (one of them the Horticulture board), and about 30 percent less wall time (board runtimes sum to 1717 s and 1707 s against 2430 s) at 2.2 times the CPU (7810 s against 3502 s: 4.5 CPU seconds per wall second against 1.4, although both specs ask for 1 thread; the cause was not looked into). Rule 2 fails twice (1 newly clean board where 2 are needed, 6 boards that lose clean status), rule 3 on the 24 losses. The two 2.5.0 runs agree almost exactly, so the load overlap of caveat (a) does not touch the result. Inner router: these numbers are about plain Freerouting and give no reason to move fr-keepout to 2.5.0; a keepout version on 2.5.0 was not measured. For scale, the champion bar (fr-keepout v16, inner router 2.4.1) has mean T2 0.93022 and 0 shorts (worst of its 3 runs, summed over the boards) on the same 56 boards. Trying 2.5.0 inside the line would be a new fr-keepout version.

## Gain rules

rule | met | numbers
--- | --- | ---
1 mean T2 | no | -0.02667 against 0.01000
2 clean boards | no | newly clean in both runs 1, clean in one run only 0, no longer clean 6
3 one board +0.10 | no | boards up 0.10 in both runs 4, losses 24
never a gain | does not apply | new T0 failures [], new T1 failures []

## Boards past the threshold

board | 2.4.1 T2 | 2.5.0 r1 | r2 | diff | threshold | 2.4.1 clean | 2.5.0 clean runs | T1 2.4.1 / r1 / r2
--- | --- | --- | --- | --- | --- | --- | --- | ---
Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | 0.000 | 0.910 | 0.910 | +0.910 | 0.030 | no | 0 | None / 0.0 / 0.0
rotorcontrol_nanomount | 0.889 | 1.000 | 1.000 | +0.111 | 0.030 | no | 2 | 0.0 / 0.0 / 0.0
prog-cc-100mA_prog-cc-100mA | 0.879 | 0.985 | 0.985 | +0.106 | 0.052 | no | 0 | 0.0 / 0.0 / 0.0
NRC2016_usb_sio | 0.494 | 0.554 | 0.554 | +0.060 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
deskbot_breakout | 0.824 | 0.882 | 0.882 | +0.059 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
kitspace_120-channel-test-board | 0.550 | 0.598 | 0.598 | +0.048 | 0.035 | no | 0 | 0.0 / 0.0 / 0.0
wavegen_waveform-generator | 0.911 | 0.959 | 0.959 | +0.048 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
esp-leipa_esp-12 | 0.565 | 0.609 | 0.609 | +0.043 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
kitspace_BalthazarKeyboard3-keycaps | 0.959 | 0.997 | 0.997 | +0.038 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
mechkeys_isp | 0.774 | 0.806 | 0.806 | +0.032 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
nRF24breakoutBoard_nRF24-breakout | 1.000 | 0.700 | 0.700 | -0.300 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
RASPMINI_RASPmini | 1.000 | 0.764 | 0.764 | -0.236 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
mechkeys_lfk78-jtag | 1.000 | 0.800 | 0.800 | -0.200 | 0.030 | yes | 0 | 0.0 / 0.0 / 0.0
kitspace_tt_nano_HAT_b1 | 1.000 | 0.812 | 0.812 | -0.188 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
ponchoeduciaaiot_ponchoeduciaaiot | 0.991 | 0.809 | 0.809 | -0.183 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
kitspace_flypi | 0.982 | 0.807 | 0.807 | -0.175 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
tiny-8088_Computer | 0.979 | 0.820 | 0.820 | -0.158 | 0.030 | no | 0 | 11.0 / 0.0 / 0.0
kitspace_PIS | 1.000 | 0.851 | 0.851 | -0.149 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
kitspace_Control_20Board | 0.996 | 0.851 | 0.851 | -0.145 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
4_digit_hex_display_4_digit_display | 0.731 | 0.593 | 0.593 | -0.139 | 0.056 | no | 0 | 0.0 / 0.0 / 0.0
ESPLux_Board | 0.926 | 0.796 | 0.796 | -0.130 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
srambo_1_srambo_1 | 0.591 | 0.477 | 0.477 | -0.114 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
pwm-2420-lus_pwm-2420-lus | 0.901 | 0.791 | 0.791 | -0.110 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
P8000_WDC_Emulator_P8000_WDC_Emulator | 0.928 | 0.820 | 0.820 | -0.108 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
f.60_keyboard | 1.000 | 0.892 | 0.892 | -0.108 | 0.030 | yes | 0 | 0.0 / 0.0 / 0.0
karabas-nano_karabas-nano-revB | 0.777 | 0.667 | 0.682 | -0.102 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
nunchuk_rf_hw_NunchukRF_V3 | 0.755 | 0.667 | 0.667 | -0.088 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
hm-mod-rpi-rtc_hm-mod-rpi-rtc | 0.979 | 0.894 | 0.894 | -0.085 | 0.037 | no | 0 | 0.0 / 0.0 / 0.0
kitspace_trans_switch_volt_amp | 1.000 | 0.917 | 0.917 | -0.083 | 0.030 | yes | 0 | 0.0 / 0.0 / 0.0
badge2016_Badge_init | 1.000 | 0.921 | 0.921 | -0.079 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
ThinkerShield_ThinkerShield | 0.960 | 0.907 | 0.907 | -0.053 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
mppt-2420-hc_mppt-2420-hc | 0.949 | 0.908 | 0.908 | -0.041 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0
Thremal-Printer_thermal_printer | 1.000 | 0.959 | 0.959 | -0.041 | 0.030 | yes | 0 | 0.0 / 0.0 / 0.0
makerspace-emonth_load_box | 0.900 | 0.862 | 0.862 | -0.038 | 0.030 | no | 0 | 0.0 / 0.0 / 0.0

## Clean, T0, T1

- Newly clean in both runs: ['rotorcontrol_nanomount'].
- Clean in one 2.5.0 run only (2.4.1 not clean): none.
- Clean on 2.4.1, not clean in both 2.5.0 runs: ['AmpOne_dev-AmpOne', 'Thremal-Printer_thermal_printer', 'f.60_keyboard', 'kitspace_led_driver', 'kitspace_trans_switch_volt_amp', 'mechkeys_lfk78-jtag'].
- Boards with shorts: 2.4.1 ['Aleste-520EX_aleste', 'tiny-8088_Computer']; 2.5.0 run 1 none, run 2 none.
- DRC reports at kicad-cli's cap (boards): 2.4.1 13, 2.5.0 [14, 14]; T3 a lower bound on 4 and [4, 4] boards; capped T1/T2 types: [[], []].

## Caveat (a): run 1 against run 2

Run 1 (23:33 to 00:11) overlapped the builder's foreground routing of 12 placement boards on CPUs 8-15,24-31 (pcb-byh step 2, inside 23:53 to 00:02); run 2 (00:11 to 00:48) had only a placer-only measurement beside it (pcb-yf8, 00:28 to 00:30). Run means 0.84580 and 0.84606. Boards with different T2 in the two runs: 1 of 56 (karabas-nano_karabas-nano-revB 0.667 / 0.682, threshold 0.030); by more than max(.03, 3 x v16 spread): 0. Clean status differs on 0 boards.

## Caveat (b): error rows

- 2.5.0 run 1: no error row.
- 2.5.0 run 2: no error row.
- 2.4.1: Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4: DRCError: legal-completion pruning did not converge (pcb-bmg).
- Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 on 2.5.0: T2 [0.91018, 0.91018], T0 ok [True, True], shorts [0.0, 0.0], clean runs 0, error [None, None], Freerouting unrouted [0, 0]; 2.4.1 scored it T2 0.0 with error 'DRCError: legal-completion pruning did not converge'.
- An error row counts as e5 counts it (T0 failure, T2 = 0). Mean with error rows: 0.84593 against 0.87260; without boards ['Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4'] (arithmetic only): 0.84476 against 0.88847.

## Time and CPU

run | sum of board runtimes s | sum of board CPU s | CPU / runtime | rows at or over 300 s | rows at Freerouting's job timeout | Freerouting exit counts | max runtime s
--- | --- | --- | --- | --- | --- | --- | ---
freerouting-2.4.1-e5-aa1 | 2430.4 | 3502.5 | 1.44 | 0 | 6 | {'ok': 56} | 208.388
freerouting-2.5.0-e5-r1 | 1717.5 | 7810.1 | 4.55 | 0 | 4 | {'ok': 56} | 207.538
freerouting-2.5.0-e5-r2 | 1706.8 | 7801.7 | 4.57 | 0 | 4 | {'ok': 56} | 207.255

Both specs ask Freerouting for 1 thread and give each board the same 300 s wall budget; the budget is wall time, so a router that uses more CPU inside it gets more compute.

No line_gain (plain Freerouting belongs to no method line), no hidden-test run, no champions.json change, nothing appended to scoreboard/evaluated.txt.
