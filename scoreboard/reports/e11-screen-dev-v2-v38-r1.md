# Screen fr-keepout@v38-e11-r1 (e11, one run) vs fr-keepout@v37 (e10, runs 1-3) (e10, 3 runs), dev-v2-rs2

In short: the router version that may add its own copper pour finished one more large board (a charger board,
with one added pour that passed every check), but it lost another large board (an LED driver) that the current
router finishes in every run. The rule, set before any result was in, allows no lost board, so this version does not
count as a gain. It gets no check runs, and its line of work pauses. No answer needed.

**Screen word: NO GAIN** (failed: no_lost)

line_gain: verdict no; rule: pre-ruled screen (lead, REVIEW c20261022-002729-c1, before any v38 row; scoreboard/tools/screen_e11.py RULES, sha 72bcd9fc): GAIN needs none of v37's 43 boards clean in every run lost; Horticulture_Light_EQ (large) is lost (T2 .9948, not clean), so NO GAIN although mppt-2420 (large) is newly clean with 1 added pour; no confirm runs; the line parks; vs fr-keepout@v37 (e10, runs 1-3).

Horticulture_Light_EQ (informational, from the stored router summary lines, runs/referee/pcb-zbd6/horti_line.json): Freerouting ended the same in all 4 runs (2 unrouted). In v37's 3 runs the reroute and fallback stages closed every connection (fallback 6 open -> 0); in v38 the reroute stage changed nothing (235 -> 235 errors) and the fallback left 1 (6 -> 1). The pour stage then read 2 opens before and 2 after (4 pours tried on the two Analog_Control nets, none kept). Runtime v38 128.4 s vs v37 285.7 / 234.7 / 223.4 s. The switch also holds 30 s of the budget back from the main route; this run ended at 128 s of 530 s, so the hold did not bind here, and one run cannot tell the switch from route-to-route spread.

Clean: 44 of 56 (small/medium/large 25/11/8) vs the bar's 43 clean in every run (25/10/8; per run 44/44/44). Mean T2 0.9805 vs 0.9822 (drop +0.001734, limit 0.005). Counted errors 0 vs 0/0/1.

Key boards clean: pcbench__mppt-2420-hc_mppt-2420-hc; not clean: none. Gained (clean in no bar run, clean here): pcbench__mppt-2420-hc_mppt-2420-hc. Flippers (count neither way): pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__wavegen_waveform-generator; clean here: pcbench__wavegen_waveform-generator.
New T0/T1 failures: none. Censored (time cap) in the candidate: none.

Lost (clean in every bar run, not here): 1
- pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 (large): status ok, T0 True, T1 0, T2 0.9948, opens 4, counted errors 0 (none)

Added pours (boards with an added zone: 6; flagged with a T0 fail, a short or a counted error: none):
- pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator (large): 2 added, 2 pass the pour rule; nets /DA1, /PC2; layers B.Cu, F.Cu; T0 True, T1 0, counted errors 0, clean no
- pcbench__karabas-nano_karabas-nano-revB (large): 1 added, 1 pass the pour rule; nets +3V3; layers B.Cu; T0 True, T1 0, counted errors 0, clean no
- pcbench__kitspace_BalthazarKeyboard3-keycaps (large): 1 added, 1 pass the pour rule; nets row3; layers In1.Cu; T0 True, T1 0, counted errors 0, clean no
- pcbench__kitspace_PSLab (large): 1 added, 1 pass the pour rule; nets PVS2; layers B.Cu; T0 True, T1 0, counted errors 0, clean no
- pcbench__mppt-2420-hc_mppt-2420-hc (large): 1 added, 1 pass the pour rule; nets +3V3; layers F.Cu; T0 True, T1 0, counted errors 0, clean yes
- pcbench__ponchoeduciaaiot_ponchoeduciaaiot (medium): 1 added, 1 pass the pour rule; nets Net-(R14-Pad2); layers B.Cu; T0 True, T1 0, counted errors 0, clean no

| board | band | chg | clean bar runs/cand | T2 bar r1 | T2 cand | opens bar r1/cand | errors bar r1/cand | pours | status cand | runtime cand s |
|---|---|---|---|---|---|---|---|---|---|---|
| pcbench__4_digit_hex_display_4_digit_display | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 76.8 |
| pcbench__74Logic_SA_ADC_SA-ADC | large |  | 3/y | 1.0000 | 1.0000 | 1/1 | 0/0 | 0 | ok | 462.5 |
| pcbench__AVR-ZIF-Programmer_AVR-ZIF-Prog | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 9.2 |
| pcbench__Aleste-520EX_aleste | large |  | 0/n | 0.7081 | 0.5941 | 485/673 | 0/0 | 0 | ok | 580.5 |
| pcbench__AmpOne_dev-AmpOne | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 60.9 |
| pcbench__E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 8.9 |
| pcbench__ESPLux_Board | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 23.3 |
| pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | large | - | 3/n | 1.0000 | 0.9948 | 2/4 | 0/0 | 0 | ok | 128.6 |
| pcbench__NRC2016_usb_sio | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 58.2 |
| pcbench__Neptune-Hardware_DataAcquisitionBoard | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 6.9 |
| pcbench__NiMH-Charger_NiMH_Charger | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.8 |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | large |  | 0/n | 0.9634 | 0.9607 | 15/16 | 0/0 | 0 | ok | 537.6 |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | large |  | 0/n | 0.9446 | 0.9529 | 22/19 | 0/0 | 2 | ok | 503.1 |
| pcbench__PCB_serie_led_strip | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 6.6 |
| pcbench__RASPMINI_RASPmini | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 8.9 |
| pcbench__SynthDrumTrigger_Synth_Drum_Trigger | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 15.7 |
| pcbench__ThinkerShield_ThinkerShield | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 57.8 |
| pcbench__Thremal-Printer_thermal_printer | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 8.5 |
| pcbench__USBtin_USBtin | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 21.1 |
| pcbench__badge2016_Badge_init | large |  | 3/y | 1.0000 | 1.0000 | 4/4 | 0/0 | 0 | ok | 24.6 |
| pcbench__beast-phat_beast-phat | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 21.5 |
| pcbench__bypass_crossmix_bypass_crossmix | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 44.5 |
| pcbench__cat-trainer_teensy_base_pcb | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 20.9 |
| pcbench__cobwebb-junction-box_CobwebbJunctionBox | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.2 |
| pcbench__deskbot_breakout | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 18.1 |
| pcbench__esp-leipa_esp-12 | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 22.0 |
| pcbench__f.60_keyboard | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 10.9 |
| pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | small | ~ | 1/n | 0.9787 | 0.9787 | 1/1 | 0/0 | 0 | ok | 20.6 |
| pcbench__karabas-nano_karabas-nano-revB | large |  | 0/n | 0.9331 | 0.9380 | 47/44 | 0/0 | 1 | ok | 579.4 |
| pcbench__kitspace_120-channel-test-board | large |  | 0/n | 0.7229 | 0.7269 | 69/68 | 0/0 | 0 | ok | 577.9 |
| pcbench__kitspace_BalthazarKeyboard3-keycaps | large |  | 0/n | 0.9812 | 0.9843 | 6/5 | 0/0 | 1 | ok | 541.7 |
| pcbench__kitspace_Control_20Board | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 43.7 |
| pcbench__kitspace_PIS | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 17.8 |
| pcbench__kitspace_PSLab | large |  | 0/n | 0.8112 | 0.8201 | 64/61 | 0/0 | 1 | ok | 578.0 |
| pcbench__kitspace_RPi_shield | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 14.5 |
| pcbench__kitspace_dropbot-front-panel | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 247.7 |
| pcbench__kitspace_flypi | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 75.7 |
| pcbench__kitspace_led_driver | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 10.5 |
| pcbench__kitspace_ss_relay | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 8.6 |
| pcbench__kitspace_trans_switch_volt_amp | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 18.0 |
| pcbench__kitspace_tt_nano_HAT_b1 | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.8 |
| pcbench__makerspace-emonth_load_box | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 11.7 |
| pcbench__mearm-base-pcb_ServoPCB | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 35.1 |
| pcbench__mechkeys_isp | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.2 |
| pcbench__mechkeys_lfk78-jtag | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.2 |
| pcbench__mini-whip_mini-whip | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 15.8 |
| pcbench__mppt-2420-hc_mppt-2420-hc | large | + | 0/y | 0.9968 | 1.0000 | 9/8 | 0/0 | 1 | ok | 179.5 |
| pcbench__nRF24breakoutBoard_nRF24-breakout | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.1 |
| pcbench__nunchuk_rf_hw_NunchukRF_V3 | medium |  | 0/n | 0.9810 | 0.9810 | 2/2 | 0/0 | 0 | ok | 94.5 |
| pcbench__ponchoeduciaaiot_ponchoeduciaaiot | medium |  | 0/n | 0.9826 | 0.9913 | 2/1 | 0/0 | 1 | ok | 37.3 |
| pcbench__prog-cc-100mA_prog-cc-100mA | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 26.6 |
| pcbench__pwm-2420-lus_pwm-2420-lus | large |  | 0/n | 0.9841 | 0.9841 | 5/5 | 0/0 | 0 | ok | 286.4 |
| pcbench__rotorcontrol_nanomount | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.3 |
| pcbench__srambo_1_srambo_1 | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 100.1 |
| pcbench__tiny-8088_Computer | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 36.3 |
| pcbench__wavegen_waveform-generator | medium | ~ | 2/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 101.5 |

Rules: scoreboard/tools/screen_e11.py docstring; inputs and row sha256: the .json beside this file.
