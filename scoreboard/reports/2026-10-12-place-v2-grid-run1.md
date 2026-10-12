ONE RUN, NO FLOOR AND NO BAR YET: grid packing on place-v2 (35 boards), run 1 of the 3 that the suite's noise floor and grid bar will be made from; no verdict, nothing published, nothing promoted.

# place-v2 grid run 1 (grid-place-v2-e7-aa1)

- Evaluator e7, scorer p1; suite place-v2 (sha256 de7d9abe, release commit 9bf28c5); source grid packing.
- Tree: commit edbf028; `git status --porcelain -- eval` empty: True; eval/ equals the release commit's: True.
- Inner router pin: fr-keepout v21 at f5d8428 (budget 300.0 s, seed 0).
- Mean T2 0.598157 over 35 boards; clean 3 of 35; P0 fails 10; T0 fails 10; boards with shorts 3.
- Wall: 39.0 min from the first pre (2026-10-12 00:30:30) to the last post (2026-10-12 01:09:28); longest wave 4 (4.53 min).
- LOADED waves: none; marked before the wave: none. a wave is LOADED when a runs/state/load.tsv sample between its pre and post stamps or its post reading shows a 1-minute load above 21.4 (the task's 20, raised to place-v1's largest stored grid post reading 16.4 plus 5); a 1-minute load above 6 before a wave marks it.
- Closing checks failed: none (11 checks).
- no_grid_fit (placer status not ok; a result: P0 fails, T2 counts 0): 10: DasBlinkinput_Das_Blinkinput, ESP07-Breakout_ESP07-Breakout, LED_port-status_LED_port-status, LiPoSensor_lipo_sensor, Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M, NRC2016_z80, WeatherSpot_Weather_station_unit, clock_cb2, filament_extruder_extruder, phone_rtty_interface_phone_rtty_rev_b
- router_status_not_ok: 0
- router_rc_not_0: 0
- censored (time cap): 0
- scorer_error: 0
- evaluator_error: 0
- drc_report_at_cap (a DRC type at kicad-cli's report cap): 5: OpenHardwareExG_Shield_OpenHardwareExG_Shield, avr_frs_shield_avr_frs, bobc_matrix_clock, iCE40-IO_ICE40-IO_Rev_A, kitspace_120-channel-test-board

| board | wave | P0 | T0 | T1 | T2 | T3 | clean | seconds |
|---|---|---|---|---|---|---|---|---|
| DasBlinkinput_Das_Blinkinput | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| ESP07-Breakout_ESP07-Breakout | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| FlashProgrammer_flash_programmer | 1 | ok | ok | 0 | 0.7588652482269503 | 2 | no | 263.0 |
| LED_port-status_LED_port-status | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| LiPoSensor_lipo_sensor | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| NRC2016_z80 | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| NavigationThing_NavigationThing | 2 | ok | ok | 3 | 0.7777777777777778 | 32 | no | 263.9 |
| NiMH-Charger_NiMH_Charger | 3 | ok | ok | 0 | 0.9333333333333333 | 0 | no | 90.4 |
| OpenHardwareExG_Shield_OpenHardwareExG_Shield | 3 | ok | ok | 0 | 0.6178010471204188 | 3 | no | 255.5 |
| PCB_small_halogen_replacement | 3 | ok | ok | 0 | 0.9807692307692307 | 0 | no | 44.9 |
| Photodiode_dethead | 3 | ok | ok | 0 | 1.0 | 8 | no | 35.4 |
| Prototyping_Workshop_Prototyping_PCB | 4 | ok | ok | 0 | 1.0 | 0 | yes | 38.4 |
| S4A-Mini-board_s4a-mini-board | 4 | ok | ok | 0 | 0.9807692307692307 | 0 | no | 38.2 |
| TMC261-stepstick_TMC261-stepstick-v1.1 | 4 | ok | ok | 0 | 0.640495867768595 | 0 | no | 264.4 |
| ThinkerShield_ThinkerShield | 4 | ok | ok | 0 | 0.72 | 25 | no | 259.8 |
| VariableGainAmplifier_AnalogFrontEnd | 5 | ok | ok | 1 | 0.7027027027027026 | 4 | no | 262.7 |
| WeatherSpot_Weather_station_unit | 5 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| avr_frs_shield_avr_frs | 5 | ok | ok | 4 | 1.0 | 12 | no | 12.8 |
| bee-light-measurement-matrix_bee-light-measurement-matrix | 5 | ok | ok | 0 | 0.9454545454545454 | 0 | no | 258.5 |
| bobc_matrix_clock | 6 | ok | ok | 0 | 0.41081081081081083 | 0 | no | 259.4 |
| bypass_crossmix_bypass_crossmix | 6 | ok | ok | 0 | 1.0 | 0 | yes | 107.8 |
| clock_cb2 | 6 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| fan_controller_fan_controller | 6 | ok | ok | 0 | 0.991304347826087 | 0 | no | 120.8 |
| filament_extruder_extruder | 7 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| iCE40-IO_ICE40-IO_Rev_A | 7 | ok | ok | 0 | 0.9074074074074074 | 3 | no | 201.8 |
| kitspace_120-channel-test-board | 7 | ok | ok | 0 | 0.4417670682730924 | 23 | no | 260.2 |
| kitspace_Driverino-Shield | 7 | ok | ok | 0 | 0.9649122807017544 | 3 | no | 240.6 |
| kitspace_Potentiometer_mount_16LED | 8 | ok | ok | 0 | 1.0 | 0 | yes | 10.4 |
| kitspace_USB-C-Screen-Adapter-LDR6023SS | 8 | ok | ok | 0 | 0.917910447761194 | 0 | no | 238.4 |
| newer-motor-controllers_stm32f407riser | 8 | ok | ok | 0 | 0.6594202898550725 | 0 | no | 255.3 |
| phone_rtty_interface_phone_rtty_rev_b | 8 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| rgb-strip-controller__autosave-rgb-strip | 9 | ok | ok | 0 | 0.6666666666666667 | 0 | no | 64.4 |
| shutter_Shutter_V4 | 9 | ok | ok | 0 | 0.9310344827586207 | 0 | no | 57.3 |
| wavegen_wavegen-alt | 9 | ok | ok | 0 | 0.9863013698630136 | 0 | no | 126.7 |
