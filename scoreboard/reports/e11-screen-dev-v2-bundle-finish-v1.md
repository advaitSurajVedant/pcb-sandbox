# bundle-finish@v1 on dev-v2-rs2 under e11: line_gain NO

line_gain: verdict no; rule: program.md gain rule (Plateau and pivot rules), 3 candidate runs against the bar's 3 runs, flippers count nothing: T0/T1 failures added on 1 boards; gained 0 (needs 2) with 0 large (needs 1); clean in every run 45 vs 45 (gained 0, large 0; flippers clean in every candidate run 0, not counted), lost 0, T0/T1 added 1, mean T2 -0.003849; vs: fr-keepout@v40 (e11 r1-r3 on dev-v2-rs2, provisional router champion; pcb-16b5, pcb-d5az)

Router commit 10b45469. Mode full (job e11-bf1-screen-20261024-014721, exit 0). Bar: v40 clean in every run 45 ({'small': 26, 'medium': 11, 'large': 8}).

| run | clean | small | medium | large |
|---|---|---|---|---|
| cand r1 | 46 | 26 | 11 | 9 |
| cand r2 | 46 | 26 | 11 | 9 |
| cand r3 | 45 | 26 | 11 | 8 |

## Run 1: M1 line (facts for the lead's reading; no M1 word here)

Clean small 26 vs 26, medium 11 vs 11 (sum 37 vs 37). Facts: {"small_ge_26": true, "medium_ge_11": true, "no_t0_t1": true, "share_ge_0_8": false}.
Lost small/medium boards of the bar (0): none
T0/T1 on any board (0): none

Core share, run 1 (small + medium, BUNDLE_CORE_SUMMARY lines):

| band | boards | found | made | made/found | unexplained | core_s sum | handed off by reason |
|---|---|---|---|---|---|---|---|
| small | 0 | 0 | 0 | None | 0 | 0.0 (0 boards) | {} |
| medium | 0 | 0 | 0 | None | 0 | 0.0 (0 boards) | {} |
| both | 0 | 0 | 0 | None | 0 | 0.0 (0 boards) | {} |
No summary line (39): pcbench__4_digit_hex_display_4_digit_display, pcbench__AVR-ZIF-Programmer_AVR-ZIF-Prog, pcbench__E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver, pcbench__ESPLux_Board, pcbench__NRC2016_usb_sio, pcbench__Neptune-Hardware_DataAcquisitionBoard, pcbench__NiMH-Charger_NiMH_Charger, pcbench__PCB_serie_led_strip, pcbench__RASPMINI_RASPmini, pcbench__SynthDrumTrigger_Synth_Drum_Trigger, pcbench__ThinkerShield_ThinkerShield, pcbench__Thremal-Printer_thermal_printer, pcbench__USBtin_USBtin, pcbench__beast-phat_beast-phat, pcbench__bypass_crossmix_bypass_crossmix, pcbench__cat-trainer_teensy_base_pcb, pcbench__cobwebb-junction-box_CobwebbJunctionBox, pcbench__deskbot_breakout, pcbench__esp-leipa_esp-12, pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__kitspace_PIS, pcbench__kitspace_RPi_shield, pcbench__kitspace_flypi, pcbench__kitspace_led_driver, pcbench__kitspace_ss_relay, pcbench__kitspace_trans_switch_volt_amp, pcbench__kitspace_tt_nano_HAT_b1, pcbench__makerspace-emonth_load_box, pcbench__mearm-base-pcb_ServoPCB, pcbench__mechkeys_isp, pcbench__mechkeys_lfk78-jtag, pcbench__mini-whip_mini-whip, pcbench__nRF24breakoutBoard_nRF24-breakout, pcbench__nunchuk_rf_hw_NunchukRF_V3, pcbench__ponchoeduciaaiot_ponchoeduciaaiot, pcbench__prog-cc-100mA_prog-cc-100mA, pcbench__rotorcontrol_nanomount, pcbench__srambo_1_srambo_1, pcbench__wavegen_waveform-generator. Bad summary (0): none. Other keys: {}.

## Run 2: M1 line (facts for the lead's reading; no M1 word here)

Clean small 26 vs 26, medium 11 vs 11 (sum 37 vs 37). Facts: {"small_ge_26": true, "medium_ge_11": true, "no_t0_t1": true, "share_ge_0_8": false}.
Lost small/medium boards of the bar (0): none
T0/T1 on any board (0): none

Core share, run 2 (small + medium, BUNDLE_CORE_SUMMARY lines):

| band | boards | found | made | made/found | unexplained | core_s sum | handed off by reason |
|---|---|---|---|---|---|---|---|
| small | 0 | 0 | 0 | None | 0 | 0.0 (0 boards) | {} |
| medium | 0 | 0 | 0 | None | 0 | 0.0 (0 boards) | {} |
| both | 0 | 0 | 0 | None | 0 | 0.0 (0 boards) | {} |
No summary line (39): pcbench__4_digit_hex_display_4_digit_display, pcbench__AVR-ZIF-Programmer_AVR-ZIF-Prog, pcbench__E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver, pcbench__ESPLux_Board, pcbench__NRC2016_usb_sio, pcbench__Neptune-Hardware_DataAcquisitionBoard, pcbench__NiMH-Charger_NiMH_Charger, pcbench__PCB_serie_led_strip, pcbench__RASPMINI_RASPmini, pcbench__SynthDrumTrigger_Synth_Drum_Trigger, pcbench__ThinkerShield_ThinkerShield, pcbench__Thremal-Printer_thermal_printer, pcbench__USBtin_USBtin, pcbench__beast-phat_beast-phat, pcbench__bypass_crossmix_bypass_crossmix, pcbench__cat-trainer_teensy_base_pcb, pcbench__cobwebb-junction-box_CobwebbJunctionBox, pcbench__deskbot_breakout, pcbench__esp-leipa_esp-12, pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__kitspace_PIS, pcbench__kitspace_RPi_shield, pcbench__kitspace_flypi, pcbench__kitspace_led_driver, pcbench__kitspace_ss_relay, pcbench__kitspace_trans_switch_volt_amp, pcbench__kitspace_tt_nano_HAT_b1, pcbench__makerspace-emonth_load_box, pcbench__mearm-base-pcb_ServoPCB, pcbench__mechkeys_isp, pcbench__mechkeys_lfk78-jtag, pcbench__mini-whip_mini-whip, pcbench__nRF24breakoutBoard_nRF24-breakout, pcbench__nunchuk_rf_hw_NunchukRF_V3, pcbench__ponchoeduciaaiot_ponchoeduciaaiot, pcbench__prog-cc-100mA_prog-cc-100mA, pcbench__rotorcontrol_nanomount, pcbench__srambo_1_srambo_1, pcbench__wavegen_waveform-generator. Bad summary (0): none. Other keys: {}.

## Run 3: M1 line (facts for the lead's reading; no M1 word here)

Clean small 26 vs 26, medium 11 vs 11 (sum 37 vs 37). Facts: {"small_ge_26": true, "medium_ge_11": true, "no_t0_t1": false, "share_ge_0_8": false}.
Lost small/medium boards of the bar (0): none
T0/T1 on any board (1):
- pcbench__Aleste-520EX_aleste: T0 False, T1 None, status timeout, error candidate timeout

Core share, run 3 (small + medium, BUNDLE_CORE_SUMMARY lines):

| band | boards | found | made | made/found | unexplained | core_s sum | handed off by reason |
|---|---|---|---|---|---|---|---|
| small | 0 | 0 | 0 | None | 0 | 0.0 (0 boards) | {} |
| medium | 0 | 0 | 0 | None | 0 | 0.0 (0 boards) | {} |
| both | 0 | 0 | 0 | None | 0 | 0.0 (0 boards) | {} |
No summary line (39): pcbench__4_digit_hex_display_4_digit_display, pcbench__AVR-ZIF-Programmer_AVR-ZIF-Prog, pcbench__E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver, pcbench__ESPLux_Board, pcbench__NRC2016_usb_sio, pcbench__Neptune-Hardware_DataAcquisitionBoard, pcbench__NiMH-Charger_NiMH_Charger, pcbench__PCB_serie_led_strip, pcbench__RASPMINI_RASPmini, pcbench__SynthDrumTrigger_Synth_Drum_Trigger, pcbench__ThinkerShield_ThinkerShield, pcbench__Thremal-Printer_thermal_printer, pcbench__USBtin_USBtin, pcbench__beast-phat_beast-phat, pcbench__bypass_crossmix_bypass_crossmix, pcbench__cat-trainer_teensy_base_pcb, pcbench__cobwebb-junction-box_CobwebbJunctionBox, pcbench__deskbot_breakout, pcbench__esp-leipa_esp-12, pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__kitspace_PIS, pcbench__kitspace_RPi_shield, pcbench__kitspace_flypi, pcbench__kitspace_led_driver, pcbench__kitspace_ss_relay, pcbench__kitspace_trans_switch_volt_amp, pcbench__kitspace_tt_nano_HAT_b1, pcbench__makerspace-emonth_load_box, pcbench__mearm-base-pcb_ServoPCB, pcbench__mechkeys_isp, pcbench__mechkeys_lfk78-jtag, pcbench__mini-whip_mini-whip, pcbench__nRF24breakoutBoard_nRF24-breakout, pcbench__nunchuk_rf_hw_NunchukRF_V3, pcbench__ponchoeduciaaiot_ponchoeduciaaiot, pcbench__prog-cc-100mA_prog-cc-100mA, pcbench__rotorcontrol_nanomount, pcbench__srambo_1_srambo_1, pcbench__wavegen_waveform-generator. Bad summary (0): none. Other keys: {}.

## M2 table: unconnected_legal per large board (informational, decides nothing here)

| large board | v40 r1 | v40 r2 | v40 r3 | min | median | max | cand r1 | cand r2 | cand r3 | below v40 min |
|---|---|---|---|---|---|---|---|---|---|---|
| pcbench__74Logic_SA_ADC_SA-ADC | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no, no, no |
| pcbench__Aleste-520EX_aleste | 441 | 654 | 447 | 441 | 447 | 654 | 465 | 516 | None | no, no, no |
| pcbench__AmpOne_dev-AmpOne | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no, no, no |
| pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 1 | yes, yes, no |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | 12 | 13 | 13 | 12 | 13 | 13 | 17 | 11 | 13 | no, yes, no |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | 17 | 17 | 18 | 17 | 17 | 18 | 17 | 15 | 17 | no, yes, no |
| pcbench__badge2016_Badge_init | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no, no, no |
| pcbench__f.60_keyboard | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no, no, no |
| pcbench__karabas-nano_karabas-nano-revB | 40 | 39 | 41 | 39 | 40 | 41 | 39 | 41 | 40 | no, no, no |
| pcbench__kitspace_120-channel-test-board | 69 | 69 | 69 | 69 | 69 | 69 | 69 | 69 | 69 | no, no, no |
| pcbench__kitspace_BalthazarKeyboard3-keycaps | 4 | 5 | 5 | 4 | 5 | 5 | 5 | 5 | 5 | no, no, no |
| pcbench__kitspace_Control_20Board | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no, no, no |
| pcbench__kitspace_PSLab | 68 | 59 | 60 | 59 | 60 | 68 | 60 | 62 | 60 | no, no, no |
| pcbench__kitspace_dropbot-front-panel | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no, no, no |
| pcbench__mppt-2420-hc_mppt-2420-hc | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no, no, no |
| pcbench__pwm-2420-lus_pwm-2420-lus | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | no, no, no |
| pcbench__tiny-8088_Computer | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no, no, no |
Large boards below v40's min per run: [1, 3, 0]; in every run: 0. Large clean per run: [9, 9, 8] (bar 8).

Rows sha256: {"bar1": "9a7ca124a35051fb56f864e1567566ffb265c1b778685eb4b820a342e2ce4ce2", "bar2": "bd72623a72fba7e0c4e3660f4e78a38031046438eecbfd2d7770e670c92f151f", "bar3": "efcc43ae38f89fc6353c6a48af36e4793e6def16116d8d9e82e57494741e500e", "cand1": "d9d6cbc4dfe14f40010215c05d1aabd06f4bd0b0e6fb20ea6b67f5dc74c0cf87", "cand2": "627e5f531646f12011a533d2510bc6da36705fe93becae0a8351a69a1c2e2bdc", "cand3": "fbe6cf007e0ffc17b970005ba1deb4cd89240b736191ab4214290ce0f5dbe06d"}
Main-tree read accepted by: ['only_e12_stage']
Tidy / structure numbers decide nothing (owner's answer of 2026-10-21, option (a)).
