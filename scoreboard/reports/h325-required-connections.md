# Required connections: the designer's (pcb-h325 step 1, informational until e9 is released)

In short: for each of the 91 suite boards, KiCad's own connectivity (pcbnew 9.0.8) on the designer's routed board
(runs/fixtures/<board>/raw.kicad_pcb) lists the connections its copper makes. A net of n pads that the copper
joins into k groups gives n - k required connections; the k - 1 joins the designer left open are not required.
Before = pads - 1 per net (the old count, and the builder's labels); after = required. Zones with no stored
fill were filled first (pcbnew ZONE_FILLER). Lists: runs/referee/pcb-h325/req/<suite>/<board>.json
(clusters of pads, pin pairs by a shortest tree for the planner, pad keys = footprint uuid | pad number |
position in the footprint, um). Made by runs/referee/pcb-h325/required.py; check: the groups of every net
minus one, summed, equal KiCad's own unconnected count on every board.

## dev-v2: 56 boards

Before 9150, required 9077, designer-open 73 on 6 boards; made only through a zone 1400 on 40 boards. Boards with a zone that had no stored fill: 0, of them the fill changed the list on 0. (Side check, not used: refilling every zone with KiCad 9.0.8 would change the list on 7; not run on 1 old boards where it passed 2 minutes.) KiCad check 56/56; every required pad found on the suite board, same net: 50/56. On the suite's own nets (a pad the suite board leaves without a net, or in another net, can't be asked of a router): required 9053, lower on 6 boards.

| board | band | before (pads-1) | required | on suite nets | designer-open | via a zone | fill changed |
|---|---|---:|---:|---:|---:|---:|---|
| pcbench__makerspace-emonth_load_box | medium | 130 | 77 | 77 | 53 | 5 |  |
| pcbench__RASPMINI_RASPmini | small | 55 | 46 | 46 | 9 | 13 |  |
| pcbench__cat-trainer_teensy_base_pcb | small | 67 | 62 | 62 | 5 | 18 |  |
| pcbench__cobwebb-junction-box_CobwebbJunctionBox | small | 20 | 17 | 17 | 3 | 0 |  |
| pcbench__rotorcontrol_nanomount | small | 18 | 16 | 16 | 2 | 0 |  |
| pcbench__mini-whip_mini-whip | small | 28 | 27 | 27 | 1 | 8 |  |
| pcbench__4_digit_hex_display_4_digit_display | medium | 108 | 108 | 108 | 0 | 0 |  |
| pcbench__74Logic_SA_ADC_SA-ADC | large | 449 | 449 | 448 | 0 | 0 |  |
| pcbench__AVR-ZIF-Programmer_AVR-ZIF-Prog | medium | 87 | 87 | 87 | 0 | 0 |  |
| pcbench__Aleste-520EX_aleste | large | 1652 | 1652 | 1646 | 0 | 0 |  |
| pcbench__AmpOne_dev-AmpOne | large | 321 | 321 | 321 | 0 | 88 |  |
| pcbench__E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver | medium | 92 | 92 | 92 | 0 | 31 |  |
| pcbench__ESPLux_Board | small | 54 | 54 | 54 | 0 | 15 |  |
| pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | large | 389 | 389 | 389 | 0 | 251 |  |
| pcbench__NRC2016_usb_sio | medium | 83 | 83 | 83 | 0 | 15 |  |
| pcbench__Neptune-Hardware_DataAcquisitionBoard | small | 43 | 43 | 43 | 0 | 5 |  |
| pcbench__NiMH-Charger_NiMH_Charger | small | 45 | 45 | 45 | 0 | 0 |  |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | large | 383 | 383 | 382 | 0 | 97 |  |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | large | 363 | 363 | 361 | 0 | 155 |  |
| pcbench__PCB_serie_led_strip | small | 19 | 19 | 19 | 0 | 10 |  |
| pcbench__SynthDrumTrigger_Synth_Drum_Trigger | small | 51 | 51 | 51 | 0 | 16 |  |
| pcbench__ThinkerShield_ThinkerShield | medium | 87 | 87 | 87 | 0 | 19 |  |
| pcbench__Thremal-Printer_thermal_printer | small | 74 | 74 | 74 | 0 | 3 |  |
| pcbench__USBtin_USBtin | small | 54 | 54 | 54 | 0 | 15 |  |
| pcbench__badge2016_Badge_init | large | 84 | 84 | 84 | 0 | 0 |  |
| pcbench__beast-phat_beast-phat | small | 42 | 42 | 42 | 0 | 10 |  |
| pcbench__bypass_crossmix_bypass_crossmix | medium | 122 | 122 | 122 | 0 | 0 |  |
| pcbench__deskbot_breakout | small | 34 | 34 | 34 | 0 | 9 |  |
| pcbench__esp-leipa_esp-12 | small | 23 | 23 | 23 | 0 | 7 |  |
| pcbench__f.60_keyboard | large | 186 | 186 | 186 | 0 | 0 |  |
| pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | small | 47 | 47 | 47 | 0 | 16 |  |
| pcbench__karabas-nano_karabas-nano-revB | large | 619 | 619 | 613 | 0 | 59 |  |
| pcbench__kitspace_120-channel-test-board | large | 249 | 249 | 249 | 0 | 12 |  |
| pcbench__kitspace_BalthazarKeyboard3-keycaps | large | 319 | 319 | 319 | 0 | 32 |  |
| pcbench__kitspace_Control_20Board | large | 235 | 235 | 235 | 0 | 66 |  |
| pcbench__kitspace_PIS | small | 51 | 51 | 51 | 0 | 22 |  |
| pcbench__kitspace_PSLab | large | 339 | 339 | 339 | 0 | 0 |  |
| pcbench__kitspace_RPi_shield | small | 22 | 22 | 22 | 0 | 12 |  |
| pcbench__kitspace_dropbot-front-panel | large | 205 | 205 | 205 | 0 | 21 |  |
| pcbench__kitspace_flypi | medium | 134 | 134 | 134 | 0 | 40 |  |
| pcbench__kitspace_led_driver | small | 52 | 52 | 52 | 0 | 15 |  |
| pcbench__kitspace_ss_relay | small | 81 | 81 | 81 | 0 | 4 |  |
| pcbench__kitspace_trans_switch_volt_amp | medium | 36 | 36 | 36 | 0 | 14 |  |
| pcbench__kitspace_tt_nano_HAT_b1 | small | 48 | 48 | 48 | 0 | 15 |  |
| pcbench__mearm-base-pcb_ServoPCB | small | 14 | 14 | 14 | 0 | 5 |  |
| pcbench__mechkeys_isp | small | 31 | 31 | 31 | 0 | 14 |  |
| pcbench__mechkeys_lfk78-jtag | small | 10 | 10 | 10 | 0 | 0 |  |
| pcbench__mppt-2420-hc_mppt-2420-hc | large | 323 | 323 | 315 | 0 | 98 |  |
| pcbench__nRF24breakoutBoard_nRF24-breakout | small | 10 | 10 | 10 | 0 | 0 |  |
| pcbench__nunchuk_rf_hw_NunchukRF_V3 | medium | 105 | 105 | 105 | 0 | 0 |  |
| pcbench__ponchoeduciaaiot_ponchoeduciaaiot | medium | 115 | 115 | 115 | 0 | 0 |  |
| pcbench__prog-cc-100mA_prog-cc-100mA | small | 66 | 66 | 66 | 0 | 19 |  |
| pcbench__pwm-2420-lus_pwm-2420-lus | large | 314 | 314 | 314 | 0 | 74 |  |
| pcbench__srambo_1_srambo_1 | medium | 132 | 132 | 132 | 0 | 28 |  |
| pcbench__tiny-8088_Computer | large | 284 | 284 | 284 | 0 | 0 |  |
| pcbench__wavegen_waveform-generator | medium | 146 | 146 | 146 | 0 | 44 |  |

## place-v2: 35 boards

Before 4134, required 4118, designer-open 16 on 4 boards; made only through a zone 624 on 23 boards. Boards with a zone that had no stored fill: 1, of them the fill changed the list on 1. (Side check, not used: refilling every zone with KiCad 9.0.8 would change the list on 3; not run on 3 old boards where it passed 2 minutes.) KiCad check 34/35; every required pad found on the suite board, same net: 33/35. On the suite's own nets (a pad the suite board leaves without a net, or in another net, can't be asked of a router): required 4106, lower on 2 boards.

| board | band | before (pads-1) | required | on suite nets | designer-open | via a zone | fill changed |
|---|---|---:|---:|---:|---:|---:|---|
| LiPoSensor_lipo_sensor | small | 72 | 66 | 66 | 6 | 0 |  |
| newer-motor-controllers_stm32f407riser | medium | 150 | 145 | 134 | 5 | 30 |  |
| WeatherSpot_Weather_station_unit | medium | 94 | 91 | 91 | 3 | 18 |  |
| kitspace_Driverino-Shield | medium | 159 | 157 | 157 | 2 | 71 |  |
| DasBlinkinput_Das_Blinkinput | small | 72 | 72 | 72 | 0 | 21 |  |
| ESP07-Breakout_ESP07-Breakout | small | 65 | 65 | 65 | 0 | 0 |  |
| FlashProgrammer_flash_programmer | medium | 141 | 141 | 141 | 0 | 26 |  |
| LED_port-status_LED_port-status | medium | 136 | 136 | 136 | 0 | 1 |  |
| Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M | small | 76 | 76 | 76 | 0 | 15 |  |
| NRC2016_z80 | large | 290 | 290 | 290 | 0 | 23 |  |
| NavigationThing_NavigationThing | medium | 90 | 90 | 90 | 0 | 24 |  |
| NiMH-Charger_NiMH_Charger | small | 45 | 45 | 45 | 0 | 0 |  |
| OpenHardwareExG_Shield_OpenHardwareExG_Shield | large | 383 | 383 | 382 | 0 | 97 |  |
| PCB_small_halogen_replacement | small | 52 | 52 | 52 | 0 | 0 |  |
| Photodiode_dethead | small | 40 | 40 | 40 | 0 | 6 |  |
| Prototyping_Workshop_Prototyping_PCB | medium | 80 | 80 | 80 | 0 | 0 |  |
| S4A-Mini-board_s4a-mini-board | small | 52 | 52 | 52 | 0 | 15 |  |
| TMC261-stepstick_TMC261-stepstick-v1.1 | large | 242 | 242 | 242 | 0 | 0 | yes |
| ThinkerShield_ThinkerShield | medium | 87 | 87 | 87 | 0 | 19 |  |
| VariableGainAmplifier_AnalogFrontEnd | medium | 111 | 111 | 111 | 0 | 0 |  |
| avr_frs_shield_avr_frs | medium | 62 | 62 | 62 | 0 | 0 |  |
| bee-light-measurement-matrix_bee-light-measurement-matrix | medium | 165 | 165 | 165 | 0 | 28 |  |
| bobc_matrix_clock | large | 185 | 185 | 185 | 0 | 0 |  |
| bypass_crossmix_bypass_crossmix | medium | 122 | 122 | 122 | 0 | 0 |  |
| clock_cb2 | medium | 113 | 113 | 113 | 0 | 0 |  |
| fan_controller_fan_controller | medium | 115 | 115 | 115 | 0 | 54 |  |
| filament_extruder_extruder | medium | 99 | 99 | 99 | 0 | 10 |  |
| iCE40-IO_ICE40-IO_Rev_A | medium | 109 | 109 | 109 | 0 | 9 |  |
| kitspace_120-channel-test-board | large | 249 | 249 | 249 | 0 | 12 |  |
| kitspace_Potentiometer_mount_16LED | small | 32 | 32 | 32 | 0 | 0 |  |
| kitspace_USB-C-Screen-Adapter-LDR6023SS | medium | 136 | 136 | 136 | 0 | 69 |  |
| phone_rtty_interface_phone_rtty_rev_b | small | 67 | 67 | 67 | 0 | 18 |  |
| rgb-strip-controller__autosave-rgb-strip | small | 39 | 39 | 39 | 0 | 13 |  |
| shutter_Shutter_V4 | small | 58 | 58 | 58 | 0 | 3 |  |
| wavegen_wavegen-alt | medium | 146 | 146 | 146 | 0 | 42 |  |

