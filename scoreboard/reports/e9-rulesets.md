# e9 rule sets and the designer's own errors (pcb-mrxc steps 0-1)

One rule set a board, written by eval/rulesets.py (its docstring holds every rule), staged under
runs/referee/pcb-mrxc/rs/<suite>/<id>/ (input.kicad_pro, input.kicad_dru, input.rules.json with each value
and its reason, input.designer.json). The same boards make dev-v2-w1 and place-v2-w1: their rule sets are
these (e8's per-net width classes are not carried over).

## Fab limits used (once, with sources)
- Standard (every board, 2 and 4 copper layers): track 0.15, gap 0.15, via drill 0.3 with a 0.6 pad, annular
  ring 0.13, copper to board edge 0.3 mm. Source: program.md, Goal contract "Rule sets".
- Hole to copper 0.25, hole to hole 0.25 mm: program.md names none; KiCad's default board setup, which every
  suite board already carries.
- Advanced (only inside the courtyard of a part whose own pads need it): track 0.10, gap 0.10 mm. Source:
  JLCPCB's published 1-2 layer minimum trace/space (jlcpcb.com/capabilities/pcb-capabilities), from the
  Referee's knowledge, not fetched (no network source added).
- A board's own stricter value wins ("board" below); its looser values are not used.
- No designer copper exists: both suites' reference boards are the designers' placed boards without tracks,
  so fine-pitch exceptions come from pad geometry, and the designer lists hold part and layout errors only.

## Short table
Columns: copper layers, pads, band; board minimums (track / gap / edge, mm; * = the board's own stricter
value); net classes as name width/gap; part exceptions as ref gap/neck (mm; ~ = no courtyard, by net);
designer errors by type (count).

| suite | board | L | pads | band | track/gap/edge | classes | part exceptions | designer errors |
|---|---|---|---|---|---|---|---|---|
| dev-v2 | pcbench__4_digit_hex_display_4_digit_display | 4 | 188 | medium | 0.1778*/0.15/0.5* | Default 0.1778/0.1778, Power 0.2286/0.2286 | - | - |
| dev-v2 | pcbench__74Logic_SA_ADC_SA-ADC | 2 | 604 | large | 0.15/0.15/0.5* | Default 0.25/0.15 | - | solder_mask_bridge 96 |
| dev-v2 | pcbench__AVR-ZIF-Programmer_AVR-ZIF-Prog | 2 | 141 | medium | 0.2*/0.15/0.5* | Default 0.3/0.25 | - | solder_mask_bridge 3 |
| dev-v2 | pcbench__Aleste-520EX_aleste | 2 | 2210 | large | 0.2*/0.15/0.5* | Default 0.4/0.2 | - | courtyards_overlap 20 |
| dev-v2 | pcbench__AmpOne_dev-AmpOne | 2 | 403 | large | 0.15/0.15/0.5* | Default 0.3/0.15, 89Ohm 0.3/0.5 | - | - |
| dev-v2 | pcbench__E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver | 2 | 128 | medium | 0.1524*/0.15/0.5* | Default 0.254/0.254 | - | malformed_courtyard 16 |
| dev-v2 | pcbench__ESPLux_Board | 2 | 87 | small | 0.2*/0.15/0.5* | Default 0.25/0.2, Power 1.25/0.2 | - | malformed_courtyard 2 |
| dev-v2 | pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | 2 | 437 | large | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | annular_width 199, drill_out_of_range 3, malformed_courtyard 3, solder_mask_bridge 24 |
| dev-v2 | pcbench__NRC2016_usb_sio | 2 | 158 | medium | 0.1524*/0.15/0.5* | Default 0.254/0.1524 | - | courtyards_overlap 7 |
| dev-v2 | pcbench__Neptune-Hardware_DataAcquisitionBoard | 2 | 58 | small | 0.254*/0.15/0.5* | Default 0.508/0.2, +5V 1.27/0.2, PRBGND 1.27/0.2 | - | - |
| dev-v2 | pcbench__NiMH-Charger_NiMH_Charger | 2 | 80 | small | 0.4*/0.15/0.5* | Default 0.4/0.15, Power 1/0.25 | - | courtyards_overlap 2 |
| dev-v2 | pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | 4 | 540 | large | 0.254*/0.15/0.5* | Default 0.254/0.2032, Power 0.508/0.2032 | U1~ -/0.248 | - |
| dev-v2 | pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | 2 | 486 | large | 0.2032*/0.15/0.5* | Default 0.2032/0.254, 12V 1.0008/0.254, 5V 1.0008/0.254, Power 1.0008/0.254 | - | annular_width 163, courtyards_overlap 7, drill_out_of_range 163, solder_mask_bridge 2 |
| dev-v2 | pcbench__PCB_serie_led_strip | 2 | 22 | small | 0.2*/0.15/0.5* | Default 1/0.2 | - | - |
| dev-v2 | pcbench__RASPMINI_RASPmini | 2 | 92 | small | 0.2*/0.15/0.5* | Default 0.254/0.254, 5V 0.762/0.254, Power 0.508/0.254 | - | courtyards_overlap 3, malformed_courtyard 32 |
| dev-v2 | pcbench__SynthDrumTrigger_Synth_Drum_Trigger | 2 | 73 | small | 0.254*/0.15/0.5* | Default 0.5/0.4 | - | - |
| dev-v2 | pcbench__ThinkerShield_ThinkerShield | 2 | 130 | medium | 0.2*/0.15/0.5* | Default 0.2/0.2, Power 0.4/0.2 | - | - |
| dev-v2 | pcbench__Thremal-Printer_thermal_printer | 2 | 117 | small | 0.2*/0.15/0.5* | Default 0.25/0.2, high_power 1.2/0.2, motor 0.7/0.2, power 1/0.2, signal 0.4/0.2 | - | - |
| dev-v2 | pcbench__USBtin_USBtin | 2 | 87 | small | 0.2*/0.15/0.5* | Default 0.5/0.2 | - | solder_mask_bridge 4 |
| dev-v2 | pcbench__badge2016_Badge_init | 2 | 668 | large | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | solder_mask_bridge 199 |
| dev-v2 | pcbench__beast-phat_beast-phat | 2 | 84 | small | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | - |
| dev-v2 | pcbench__bypass_crossmix_bypass_crossmix | 2 | 166 | medium | 0.2*/0.15/0.5* | Default 0.25/0.2, Power 0.5/0.2 | - | courtyards_overlap 3 |
| dev-v2 | pcbench__cat-trainer_teensy_base_pcb | 2 | 94 | small | 0.1524*/0.15/0.5* | Default 0.1524/0.1524, Current 1.0668/0.254, Power 0.6096/0.1524 | - | - |
| dev-v2 | pcbench__cobwebb-junction-box_CobwebbJunctionBox | 2 | 34 | small | 0.2*/0.15/0.5* | Default 2.2/0.3 | - | - |
| dev-v2 | pcbench__deskbot_breakout | 2 | 77 | small | 0.1524*/0.15/0.5* | Default 0.254/0.254, Power 1.016/0.254 | - | - |
| dev-v2 | pcbench__esp-leipa_esp-12 | 2 | 50 | small | 0.1524*/0.15/0.5* | Default 0.1524/0.1524 | - | malformed_courtyard 2 |
| dev-v2 | pcbench__f.60_keyboard | 2 | 283 | large | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | - |
| dev-v2 | pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | 2 | 65 | small | 0.2*/0.15/0.5* | Default 0.25/0.2, Power 0.3/0.25 | - | - |
| dev-v2 | pcbench__karabas-nano_karabas-nano-revB | 2 | 826 | large | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | courtyards_overlap 1, solder_mask_bridge 199 |
| dev-v2 | pcbench__kitspace_120-channel-test-board | 2 | 378 | large | 0.1778*/0.15/0.5* | Default 0.1778/0.1778 | - | - |
| dev-v2 | pcbench__kitspace_BalthazarKeyboard3-keycaps | 4 | 443 | large | 0.2*/0.15/0.5* | Default 0.25/0.2, wider 0.5/0.2 | - | courtyards_overlap 2 |
| dev-v2 | pcbench__kitspace_Control_20Board | 2 | 428 | large | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | courtyards_overlap 4, solder_mask_bridge 4 |
| dev-v2 | pcbench__kitspace_PIS | 2 | 85 | small | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | courtyards_overlap 9, solder_mask_bridge 75 |
| dev-v2 | pcbench__kitspace_PSLab | 4 | 479 | large | 0.254*/0.15/0.5* | Default 0.3048/0.156 | - | courtyards_overlap 8 |
| dev-v2 | pcbench__kitspace_RPi_shield | 2 | 54 | small | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | courtyards_overlap 5 |
| dev-v2 | pcbench__kitspace_dropbot-front-panel | 4 | 356 | large | 0.15/0.15/0.5* | Default 0.15/0.15, PWR 0.5/0.15 | - | annular_width 130, courtyards_overlap 2, solder_mask_bridge 22 |
| dev-v2 | pcbench__kitspace_flypi | 2 | 194 | medium | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | - |
| dev-v2 | pcbench__kitspace_led_driver | 2 | 67 | small | 0.2*/0.15/0.5* | Default 0.25/0.2, power_line 1/0.3, thick 0.75/0.3 | - | - |
| dev-v2 | pcbench__kitspace_ss_relay | 2 | 108 | small | 0.2*/0.15/0.5* | Default 0.75/0.45, half 0.5/0.3 | - | - |
| dev-v2 | pcbench__kitspace_trans_switch_volt_amp | 2 | 146 | medium | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | - |
| dev-v2 | pcbench__kitspace_tt_nano_HAT_b1 | 2 | 84 | small | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | courtyards_overlap 12 |
| dev-v2 | pcbench__makerspace-emonth_load_box | 2 | 232 | medium | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | courtyards_overlap 2, solder_mask_bridge 61 |
| dev-v2 | pcbench__mearm-base-pcb_ServoPCB | 2 | 20 | small | 0.2*/0.15/0.5* | Default 0.5/0.2, POWER 1/0.5 | - | - |
| dev-v2 | pcbench__mechkeys_isp | 2 | 43 | small | 0.1778*/0.15/0.5* | Default 0.1778/0.1778 | - | courtyards_overlap 1, drill_out_of_range 6 |
| dev-v2 | pcbench__mechkeys_lfk78-jtag | 2 | 20 | small | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | - |
| dev-v2 | pcbench__mini-whip_mini-whip | 2 | 37 | small | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | - |
| dev-v2 | pcbench__mppt-2420-hc_mppt-2420-hc | 4 | 428 | large | 0.2*/0.15/0.5* | Default 0.25/0.2, Power 0.4/0.2 | U2 -/0.2 | courtyards_overlap 8 |
| dev-v2 | pcbench__nRF24breakoutBoard_nRF24-breakout | 2 | 18 | small | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | courtyards_overlap 1 |
| dev-v2 | pcbench__nunchuk_rf_hw_NunchukRF_V3 | 2 | 177 | medium | 0.2032*/0.15/0.5* | Default 0.2032/0.1524 | - | courtyards_overlap 4 |
| dev-v2 | pcbench__ponchoeduciaaiot_ponchoeduciaaiot | 2 | 213 | medium | 0.5*/0.15/0.5* | Default 0.8/0.7, INS_BUS 0.8/0.5, LEDS 0.8/0.4, MODULE NETS 0.5/0.2, OUTS BUS 0.7/0.5, PONCHO_CONNECTORS 0.8/0.4 | - | courtyards_overlap 3, solder_mask_bridge 33 |
| dev-v2 | pcbench__prog-cc-100mA_prog-cc-100mA | 2 | 90 | small | 0.2*/0.15/0.5* | Default 0.25/0.2, 4 0.4/0.2, five 0.5/0.2 | - | - |
| dev-v2 | pcbench__pwm-2420-lus_pwm-2420-lus | 2 | 407 | large | 0.25*/0.15/0.5* | Default 0.25/0.2, Power 0.4/0.2 | U1 -/0.25 | courtyards_overlap 3, solder_mask_bridge 44 |
| dev-v2 | pcbench__rotorcontrol_nanomount | 2 | 56 | small | 0.1524*/0.15/0.5* | Default 0.5/0.5 | - | - |
| dev-v2 | pcbench__srambo_1_srambo_1 | 2 | 235 | medium | 0.2*/0.15/0.5* | Default 0.254/0.19, Power 1/0.19 | - | solder_mask_bridge 96 |
| dev-v2 | pcbench__tiny-8088_Computer | 2 | 459 | large | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | - |
| dev-v2 | pcbench__wavegen_waveform-generator | 2 | 211 | medium | 0.1778*/0.15/0.5* | Default 0.254/0.1778, Power 0.508/0.1778 | - | courtyards_overlap 10 |
| place-v2 | DasBlinkinput_Das_Blinkinput | 4 | 93 | small | 0.1524*/0.15/0.5* | Default 0.254/0.254, Power 0.6096/0.254 | - | - |
| place-v2 | ESP07-Breakout_ESP07-Breakout | 2 | 89 | small | 0.2*/0.15/0.5* | Default 0.3/0.35, small 0.2/0.35 | - | - |
| place-v2 | FlashProgrammer_flash_programmer | 2 | 215 | medium | 0.2*/0.15/0.5* | Default 0.2032/0.2032 | - | courtyards_overlap 5 |
| place-v2 | LED_port-status_LED_port-status | 2 | 153 | medium | 0.254*/0.15/0.5* | Default 0.3/0.3 | D1 0.23/0.254, D10 0.23/0.254, D11 0.23/0.254, D12 0.23/0.254, D13 0.23/0.254, D14 0.23/0.254, D15 0.23/0.254, D16 0.23/0.254, D2 0.23/0.254, D3 0.23/0.254, D4 0.23/0.254, D5 0.23/0.254, D6 0.23/0.254, D7 0.23/0.254, D8 0.23/0.254, D9 0.23/0.254 | - |
| place-v2 | LiPoSensor_lipo_sensor | 2 | 116 | small | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | courtyards_overlap 1 |
| place-v2 | Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M | 2 | 110 | small | 0.254*/0.15/0.5* | Default 0.254/0.253 | - | courtyards_overlap 8 |
| place-v2 | NRC2016_z80 | 2 | 350 | large | 0.1778*/0.15/0.5* | Default 0.3048/0.1778, power 0.45/0.1778 | - | courtyards_overlap 15 |
| place-v2 | NavigationThing_NavigationThing | 2 | 132 | medium | 0.2*/0.15/0.5* | Default 0.3/0.2 | - | courtyards_overlap 1 |
| place-v2 | NiMH-Charger_NiMH_Charger | 2 | 80 | small | 0.4*/0.15/0.5* | Default 0.4/0.15, Power 1/0.25 | - | courtyards_overlap 2 |
| place-v2 | OpenHardwareExG_Shield_OpenHardwareExG_Shield | 4 | 540 | large | 0.254*/0.15/0.5* | Default 0.254/0.2032, Power 0.508/0.2032 | U1~ -/0.248 | - |
| place-v2 | PCB_small_halogen_replacement | 2 | 89 | small | 0.2*/0.15/0.5* | Default 1/0.2 | - | courtyards_overlap 8 |
| place-v2 | Photodiode_dethead | 2 | 54 | small | 0.254*/0.15/0.5* | Default 0.254/0.254 | - | - |
| place-v2 | Prototyping_Workshop_Prototyping_PCB | 2 | 135 | medium | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | courtyards_overlap 3 |
| place-v2 | S4A-Mini-board_s4a-mini-board | 2 | 81 | small | 0.254*/0.15/0.5* | Default 0.381/0.254, power 1.016/0.254 | - | courtyards_overlap 4 |
| place-v2 | TMC261-stepstick_TMC261-stepstick-v1.1 | 2 | 331 | large | 0.2*/0.15/0.5* | Default 0.2032/0.2032 | - | - |
| place-v2 | ThinkerShield_ThinkerShield | 2 | 130 | medium | 0.2*/0.15/0.5* | Default 0.2/0.2, Power 0.4/0.2 | - | - |
| place-v2 | VariableGainAmplifier_AnalogFrontEnd | 2 | 161 | medium | 0.254*/0.15/0.5* | Default 0.3048/0.2032 | - | courtyards_overlap 1 |
| place-v2 | WeatherSpot_Weather_station_unit | 2 | 144 | medium | 0.1524*/0.15/0.5* | Default 0.254/0.1524 | - | courtyards_overlap 1 |
| place-v2 | avr_frs_shield_avr_frs | 2 | 122 | medium | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | courtyards_overlap 8 |
| place-v2 | bee-light-measurement-matrix_bee-light-measurement-matrix | 2 | 226 | medium | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | - |
| place-v2 | bobc_matrix_clock | 2 | 284 | large | 0.254*/0.15/0.5* | Default 0.254/0.254, power 0.4064/0.254 | - | - |
| place-v2 | bypass_crossmix_bypass_crossmix | 2 | 166 | medium | 0.2*/0.15/0.5* | Default 0.25/0.2, Power 0.5/0.2 | - | courtyards_overlap 3 |
| place-v2 | clock_cb2 | 2 | 165 | medium | 0.2*/0.15/0.5* | Default 0.25/0.2, POWER 0.5/0.2 | - | - |
| place-v2 | fan_controller_fan_controller | 2 | 158 | medium | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | - |
| place-v2 | filament_extruder_extruder | 2 | 130 | medium | 0.2*/0.15/0.5* | Default 0.4/0.2 | - | - |
| place-v2 | iCE40-IO_ICE40-IO_Rev_A | 2 | 164 | medium | 0.2*/0.15/0.5* | Default 0.2032/0.2032 | - | - |
| place-v2 | kitspace_120-channel-test-board | 2 | 378 | large | 0.1778*/0.15/0.5* | Default 0.1778/0.1778 | - | - |
| place-v2 | kitspace_Driverino-Shield | 2 | 191 | medium | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | - |
| place-v2 | kitspace_Potentiometer_mount_16LED | 2 | 80 | small | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | - |
| place-v2 | kitspace_USB-C-Screen-Adapter-LDR6023SS | 2 | 193 | medium | 0.15/0.15/0.5* | Default 0.2/0.157 | - | courtyards_overlap 24 |
| place-v2 | newer-motor-controllers_stm32f407riser | 4 | 241 | medium | 0.2*/0.15/0.5* | Default 0.5/0.2, wide 0.3/0.2 | U1~ 0.197/0.2 | courtyards_overlap 2 |
| place-v2 | phone_rtty_interface_phone_rtty_rev_b | 2 | 91 | small | 0.2*/0.15/0.5* | Default 0.25/0.2 | - | courtyards_overlap 18 |
| place-v2 | rgb-strip-controller__autosave-rgb-strip | 2 | 55 | small | 0.2*/0.15/0.5* | Default 0.508/0.15, PWR 1.016/0.15, RST 0.762/0.15 | - | - |
| place-v2 | shutter_Shutter_V4 | 2 | 92 | small | 0.2*/0.15/0.5* | Default 0.5/0.2, Power 1/0.5 | - | - |
| place-v2 | wavegen_wavegen-alt | 2 | 211 | medium | 0.1524*/0.15/0.5* | Default 0.254/0.1778, Power 0.508/0.1778 | - | courtyards_overlap 8 |

## Designer errors, by type (boards with the type / errors)

- dev-v2: 31 of 56 boards have designer errors; annular_width 3/492; courtyards_overlap 22/117; drill_out_of_range 3/172; malformed_courtyard 5/55; solder_mask_bridge 14/862
- place-v2: 17 of 35 boards have designer errors; courtyards_overlap 17/112

Designer lists that hit kicad-cli's cap of 199 a type (3; the list of that type is incomplete, so step 2 must complete it before it exempts anything):
- dev-v2 pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4: annular_width
- dev-v2 pcbench__badge2016_Badge_init: solder_mask_bridge
- dev-v2 pcbench__karabas-nano_karabas-nano-revB: solder_mask_bridge
