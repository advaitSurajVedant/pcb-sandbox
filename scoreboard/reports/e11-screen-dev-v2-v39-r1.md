# Screen fr-keepout@v39-e11-r1 (e11, one run) vs fr-keepout@v37 (e10, runs 1-3) (e10, 3 runs), dev-v2-rs2

**Screen word: NO GAIN** (failed: no_lost)

line_gain: verdict no; rule: screen word (scoreboard/tools/screen_e11.py RULES, sha 72bcd9fc, pre-ruled at REVIEW c20261022-002729-c1): GAIN needs none of v37's 43 boards clean in every bar run lost; Horticulture_Light_EQ (large) is lost in v39's only run (3 opens, T2 .9974), so NO GAIN although mppt-2420 (large) is newly clean with 1 kept pour (clean 44 vs 43). The 'GAIN except the flipper' reading excused Horticulture only pending confirm runs; those were dropped by the lead (PLAN c20261022-104849-c1) after v40, which replaced them, lost Horticulture in 3 of 3 runs, and program.md excuses no lost board (REVIEW c20261022-102712-c1); vs fr-keepout@v37 (e10, runs 1-3).

Clean: 44 of 56 (small/medium/large 25/11/8) vs the bar's 43 clean in every run (25/10/8; per run 44/44/44). Mean T2 0.9830 vs 0.9822 (drop -0.000835, limit 0.005). Counted errors 1 vs 0/0/1.

Key boards clean: pcbench__mppt-2420-hc_mppt-2420-hc; not clean: none. Gained (clean in no bar run, clean here): pcbench__mppt-2420-hc_mppt-2420-hc. Flippers (count neither way): pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__wavegen_waveform-generator; clean here: pcbench__wavegen_waveform-generator.
New T0/T1 failures: none. Censored (time cap) in the candidate: none.

Lost (clean in every bar run, not here): 1
- pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 (large): status ok, T0 True, T1 0, T2 0.9974, opens 3, counted errors 1 (track_dangling 1)

Added pours (boards with an added zone: 6; flagged with a T0 fail, a short or a counted error: none):
- pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield (large): 1 added, 1 pass the pour rule; nets AGND; layers F.Cu; T0 True, T1 0, counted errors 0, clean no
- pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator (large): 2 added, 2 pass the pour rule; nets /PC2, /PC5; layers B.Cu, F.Cu; T0 True, T1 0, counted errors 0, clean no
- pcbench__kitspace_BalthazarKeyboard3-keycaps (large): 1 added, 1 pass the pour rule; nets row3; layers In1.Cu; T0 True, T1 0, counted errors 0, clean no
- pcbench__kitspace_PSLab (large): 1 added, 1 pass the pour rule; nets /SEN; layers B.Cu; T0 True, T1 0, counted errors 0, clean no
- pcbench__mppt-2420-hc_mppt-2420-hc (large): 1 added, 1 pass the pour rule; nets +3V3; layers F.Cu; T0 True, T1 0, counted errors 0, clean yes
- pcbench__ponchoeduciaaiot_ponchoeduciaaiot (medium): 1 added, 1 pass the pour rule; nets Net-(R14-Pad2); layers B.Cu; T0 True, T1 0, counted errors 0, clean no

| board | band | chg | clean bar runs/cand | T2 bar r1 | T2 cand | opens bar r1/cand | errors bar r1/cand | pours | status cand | runtime cand s |
|---|---|---|---|---|---|---|---|---|---|---|
| pcbench__4_digit_hex_display_4_digit_display | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 59.2 |
| pcbench__74Logic_SA_ADC_SA-ADC | large |  | 3/y | 1.0000 | 1.0000 | 1/1 | 0/0 | 0 | ok | 492.2 |
| pcbench__AVR-ZIF-Programmer_AVR-ZIF-Prog | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 9.2 |
| pcbench__Aleste-520EX_aleste | large |  | 0/n | 0.7081 | 0.7275 | 485/453 | 0/0 | 0 | ok | 572.1 |
| pcbench__AmpOne_dev-AmpOne | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 59.4 |
| pcbench__E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 8.6 |
| pcbench__ESPLux_Board | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 21.4 |
| pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | large | - | 3/n | 1.0000 | 0.9974 | 2/3 | 0/1 | 0 | ok | 210.5 |
| pcbench__NRC2016_usb_sio | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 55.7 |
| pcbench__Neptune-Hardware_DataAcquisitionBoard | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.2 |
| pcbench__NiMH-Charger_NiMH_Charger | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.3 |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | large |  | 0/n | 0.9634 | 0.9660 | 15/14 | 0/0 | 1 | ok | 564.9 |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | large |  | 0/n | 0.9446 | 0.9612 | 22/16 | 0/0 | 2 | ok | 531.7 |
| pcbench__PCB_serie_led_strip | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 6.6 |
| pcbench__RASPMINI_RASPmini | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 8.9 |
| pcbench__SynthDrumTrigger_Synth_Drum_Trigger | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 15.7 |
| pcbench__ThinkerShield_ThinkerShield | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 48.1 |
| pcbench__Thremal-Printer_thermal_printer | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 8.4 |
| pcbench__USBtin_USBtin | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 20.6 |
| pcbench__badge2016_Badge_init | large |  | 3/y | 1.0000 | 1.0000 | 4/4 | 0/0 | 0 | ok | 24.6 |
| pcbench__beast-phat_beast-phat | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 22.5 |
| pcbench__bypass_crossmix_bypass_crossmix | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 44.0 |
| pcbench__cat-trainer_teensy_base_pcb | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 20.7 |
| pcbench__cobwebb-junction-box_CobwebbJunctionBox | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.1 |
| pcbench__deskbot_breakout | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 18.1 |
| pcbench__esp-leipa_esp-12 | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 22.6 |
| pcbench__f.60_keyboard | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 10.9 |
| pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | small | ~ | 1/n | 0.9787 | 0.9787 | 1/1 | 0/0 | 0 | ok | 22.3 |
| pcbench__karabas-nano_karabas-nano-revB | large |  | 0/n | 0.9331 | 0.9331 | 47/47 | 0/0 | 0 | ok | 577.7 |
| pcbench__kitspace_120-channel-test-board | large |  | 0/n | 0.7229 | 0.7229 | 69/69 | 0/0 | 0 | ok | 578.3 |
| pcbench__kitspace_BalthazarKeyboard3-keycaps | large |  | 0/n | 0.9812 | 0.9875 | 6/4 | 0/0 | 1 | ok | 558.7 |
| pcbench__kitspace_Control_20Board | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 44.7 |
| pcbench__kitspace_PIS | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 17.3 |
| pcbench__kitspace_PSLab | large |  | 0/n | 0.8112 | 0.8201 | 64/61 | 0/0 | 1 | ok | 578.6 |
| pcbench__kitspace_RPi_shield | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 14.9 |
| pcbench__kitspace_dropbot-front-panel | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 252.5 |
| pcbench__kitspace_flypi | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 92.2 |
| pcbench__kitspace_led_driver | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 10.0 |
| pcbench__kitspace_ss_relay | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 8.6 |
| pcbench__kitspace_trans_switch_volt_amp | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 17.9 |
| pcbench__kitspace_tt_nano_HAT_b1 | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.9 |
| pcbench__makerspace-emonth_load_box | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 11.7 |
| pcbench__mearm-base-pcb_ServoPCB | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 25.1 |
| pcbench__mechkeys_isp | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.2 |
| pcbench__mechkeys_lfk78-jtag | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.2 |
| pcbench__mini-whip_mini-whip | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 15.7 |
| pcbench__mppt-2420-hc_mppt-2420-hc | large | + | 0/y | 0.9968 | 1.0000 | 9/8 | 0/0 | 1 | ok | 183.4 |
| pcbench__nRF24breakoutBoard_nRF24-breakout | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.2 |
| pcbench__nunchuk_rf_hw_NunchukRF_V3 | medium |  | 0/n | 0.9810 | 0.9810 | 2/2 | 0/0 | 0 | ok | 93.4 |
| pcbench__ponchoeduciaaiot_ponchoeduciaaiot | medium |  | 0/n | 0.9826 | 0.9913 | 2/1 | 0/0 | 1 | ok | 38.4 |
| pcbench__prog-cc-100mA_prog-cc-100mA | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 26.4 |
| pcbench__pwm-2420-lus_pwm-2420-lus | large |  | 0/n | 0.9841 | 0.9841 | 5/5 | 0/0 | 0 | ok | 282.2 |
| pcbench__rotorcontrol_nanomount | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.8 |
| pcbench__srambo_1_srambo_1 | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 100.6 |
| pcbench__tiny-8088_Computer | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 36.8 |
| pcbench__wavegen_waveform-generator | medium | ~ | 2/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 52.2 |

Rules: scoreboard/tools/screen_e11.py docstring; inputs and row sha256: the .json beside this file.

## Reading (word_v39.py)

**Screen reading: GAIN except the flipper** (tool word NO GAIN; lost pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4; excused pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4). Next: confirm runs r2 and r3 (same plan), then line_gain vs v37's 3 runs.

- pour log pcbench__mppt-2420-hc_mppt-2420-hc: {"pour": {"before": 1, "kept": ["+3V3@Top"], "tried": 4, "nets": ["+3V3"], "after": 0}, "total_s": 183.25}
- pour log pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4: {"pour": {"before": 1, "kept": [], "tried": 2, "nets": ["/White_1.5A_Set/Analog_Control"], "after": 1}, "total_s": 210.4}

**Next, by the lead's plan:** v39's confirm runs r2/r3 are not launched: the lead's plan (PLAN c20261022-073724-c1) replaces them with v40's screen and confirm (pcb-16b5, job e11-v40-r1-20261022-075056); v39's confirm runs only if v40's word is NO GAIN by a kept retry (PLAN c20261022-051641-c1). No line_gain for v39 yet; not in evaluated.txt.

**Closed by the lead:** pcb-50m7 closed by the lead 2026-10-22 17:50Z: 'Not needed: v39 repeat runs dropped; v40 screen stood for them and bundle routing (fr-keepout) parked at REVIEW c20261022-102712-c1. Lead PLAN c20261022-104849-c1.' v39 has 1 run only; its line_gain is recorded on that run and the screen word.
