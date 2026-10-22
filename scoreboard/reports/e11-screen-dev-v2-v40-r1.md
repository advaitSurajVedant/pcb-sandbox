# Screen fr-keepout@v40-e11-r1 (e11, one run) vs fr-keepout@v37 (e10, runs 1-3) (e10, 3 runs), dev-v2-rs2

**Screen word: NO GAIN** (failed: no_lost)

Clean: 45 of 56 (small/medium/large 26/11/8) vs the bar's 43 clean in every run (25/10/8; per run 44/44/44). Mean T2 0.9831 vs 0.9822 (drop -0.000871, limit 0.005). Counted errors 1 vs 0/0/1.

Key boards clean: pcbench__mppt-2420-hc_mppt-2420-hc; not clean: none. Gained (clean in no bar run, clean here): pcbench__mppt-2420-hc_mppt-2420-hc. Flippers (count neither way): pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__wavegen_waveform-generator; clean here: pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__wavegen_waveform-generator.
New T0/T1 failures: none. Censored (time cap) in the candidate: none.

Lost (clean in every bar run, not here): 1
- pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 (large): status ok, T0 True, T1 0, T2 0.9974, opens 3, counted errors 1 (track_dangling 1)

Added pours (boards with an added zone: 5; flagged with a T0 fail, a short or a counted error: none):
- pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator (large): 2 added, 2 pass the pour rule; nets /DA1, /PC2; layers B.Cu, F.Cu; T0 True, T1 0, counted errors 0, clean no
- pcbench__kitspace_BalthazarKeyboard3-keycaps (large): 1 added, 1 pass the pour rule; nets row3; layers In1.Cu; T0 True, T1 0, counted errors 0, clean no
- pcbench__kitspace_PSLab (large): 1 added, 1 pass the pour rule; nets PVS2; layers B.Cu; T0 True, T1 0, counted errors 0, clean no
- pcbench__mppt-2420-hc_mppt-2420-hc (large): 1 added, 1 pass the pour rule; nets +3V3; layers F.Cu; T0 True, T1 0, counted errors 0, clean yes
- pcbench__ponchoeduciaaiot_ponchoeduciaaiot (medium): 1 added, 1 pass the pour rule; nets Net-(R14-Pad2); layers B.Cu; T0 True, T1 0, counted errors 0, clean no

| board | band | chg | clean bar runs/cand | T2 bar r1 | T2 cand | opens bar r1/cand | errors bar r1/cand | pours | status cand | runtime cand s |
|---|---|---|---|---|---|---|---|---|---|---|
| pcbench__4_digit_hex_display_4_digit_display | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 58.7 |
| pcbench__74Logic_SA_ADC_SA-ADC | large |  | 3/y | 1.0000 | 1.0000 | 1/1 | 0/0 | 0 | ok | 493.5 |
| pcbench__AVR-ZIF-Programmer_AVR-ZIF-Prog | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 9.7 |
| pcbench__Aleste-520EX_aleste | large |  | 0/n | 0.7081 | 0.7330 | 485/444 | 0/0 | 0 | ok | 571.0 |
| pcbench__AmpOne_dev-AmpOne | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 65.1 |
| pcbench__E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 9.1 |
| pcbench__ESPLux_Board | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 21.9 |
| pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | large | - | 3/n | 1.0000 | 0.9974 | 2/3 | 0/1 | 0 | ok | 253.9 |
| pcbench__NRC2016_usb_sio | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 57.3 |
| pcbench__Neptune-Hardware_DataAcquisitionBoard | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.7 |
| pcbench__NiMH-Charger_NiMH_Charger | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 8.3 |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | large |  | 0/n | 0.9634 | 0.9686 | 15/13 | 0/0 | 0 | ok | 547.8 |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | large |  | 0/n | 0.9446 | 0.9529 | 22/19 | 0/0 | 2 | ok | 473.9 |
| pcbench__PCB_serie_led_strip | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.1 |
| pcbench__RASPMINI_RASPmini | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 9.5 |
| pcbench__SynthDrumTrigger_Synth_Drum_Trigger | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 16.2 |
| pcbench__ThinkerShield_ThinkerShield | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 61.3 |
| pcbench__Thremal-Printer_thermal_printer | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 9.0 |
| pcbench__USBtin_USBtin | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 18.9 |
| pcbench__badge2016_Badge_init | large |  | 3/y | 1.0000 | 1.0000 | 4/4 | 0/0 | 0 | ok | 25.3 |
| pcbench__beast-phat_beast-phat | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 23.0 |
| pcbench__bypass_crossmix_bypass_crossmix | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 46.1 |
| pcbench__cat-trainer_teensy_base_pcb | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 21.3 |
| pcbench__cobwebb-junction-box_CobwebbJunctionBox | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.7 |
| pcbench__deskbot_breakout | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 18.7 |
| pcbench__esp-leipa_esp-12 | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 22.6 |
| pcbench__f.60_keyboard | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 11.4 |
| pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | small | ~ | 1/y | 0.9787 | 1.0000 | 1/0 | 0/0 | 0 | ok | 23.3 |
| pcbench__karabas-nano_karabas-nano-revB | large |  | 0/n | 0.9331 | 0.9347 | 47/46 | 0/0 | 0 | ok | 577.3 |
| pcbench__kitspace_120-channel-test-board | large |  | 0/n | 0.7229 | 0.7229 | 69/69 | 0/0 | 0 | ok | 578.1 |
| pcbench__kitspace_BalthazarKeyboard3-keycaps | large |  | 0/n | 0.9812 | 0.9875 | 6/4 | 0/0 | 1 | ok | 560.2 |
| pcbench__kitspace_Control_20Board | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 47.3 |
| pcbench__kitspace_PIS | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 31.1 |
| pcbench__kitspace_PSLab | large |  | 0/n | 0.8112 | 0.7994 | 64/68 | 0/0 | 1 | ok | 577.6 |
| pcbench__kitspace_RPi_shield | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 15.8 |
| pcbench__kitspace_dropbot-front-panel | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 250.4 |
| pcbench__kitspace_flypi | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 78.7 |
| pcbench__kitspace_led_driver | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 10.5 |
| pcbench__kitspace_ss_relay | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 9.1 |
| pcbench__kitspace_trans_switch_volt_amp | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 18.5 |
| pcbench__kitspace_tt_nano_HAT_b1 | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 8.4 |
| pcbench__makerspace-emonth_load_box | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 12.3 |
| pcbench__mearm-base-pcb_ServoPCB | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 34.4 |
| pcbench__mechkeys_isp | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.8 |
| pcbench__mechkeys_lfk78-jtag | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.7 |
| pcbench__mini-whip_mini-whip | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 16.3 |
| pcbench__mppt-2420-hc_mppt-2420-hc | large | + | 0/y | 0.9968 | 1.0000 | 9/8 | 0/0 | 1 | ok | 359.4 |
| pcbench__nRF24breakoutBoard_nRF24-breakout | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 7.6 |
| pcbench__nunchuk_rf_hw_NunchukRF_V3 | medium |  | 0/n | 0.9810 | 0.9810 | 2/2 | 0/0 | 0 | ok | 476.2 |
| pcbench__ponchoeduciaaiot_ponchoeduciaaiot | medium |  | 0/n | 0.9826 | 0.9913 | 2/1 | 0/0 | 1 | ok | 524.6 |
| pcbench__prog-cc-100mA_prog-cc-100mA | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 26.7 |
| pcbench__pwm-2420-lus_pwm-2420-lus | large |  | 0/n | 0.9841 | 0.9841 | 5/5 | 0/0 | 0 | ok | 296.3 |
| pcbench__rotorcontrol_nanomount | small |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 8.3 |
| pcbench__srambo_1_srambo_1 | medium |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 101.2 |
| pcbench__tiny-8088_Computer | large |  | 3/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 37.0 |
| pcbench__wavegen_waveform-generator | medium | ~ | 2/y | 1.0000 | 1.0000 | 0/0 | 0/0 | 0 | ok | 55.2 |

Rules: scoreboard/tools/screen_e11.py docstring; inputs and row sha256: the .json beside this file.

## Reading (word_v40.py)

**Screen reading: GAIN**. Carrying: A: wavegen and hm-mod-rpi-rtc both clean; B: mppt-2420-hc clean with an accepted added pour. Tool word NO GAIN. Lost pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4; excused pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4. Next: confirm runs r2 and r3 (one plan), then line_gain vs v37's 3 runs.

- lost pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4: not excused because -; retry lines []; retry_final [0, 1, 230]; pour {"before": 1, "kept": [], "tried": 2, "nets": ["/White_1.5A_Set/Analog_Control"], "after": 1}; total_s 253.79
- boards over 570 s: pcbench__Aleste-520EX_aleste 571.011 s (ok), pcbench__karabas-nano_karabas-nano-revB 577.285 s (ok), pcbench__kitspace_120-channel-test-board 578.078 s (ok), pcbench__kitspace_PSLab 577.638 s (ok)

Reader: runs/referee/pcb-16b5/word_v40_lastline.py ran the frozen word_v40.py with a summary reader that parses only the last '{"router"' line, as its RULES define it; the frozen reader crashed on malformed intermediate summary lines of pcbench__ponchoeduciaaiot_ponchoeduciaaiot (30 of 449; every board's last line parses). No rule changed.
