ONE RUN, NO FLOOR AND NO BAR YET: grid packing on place-v2 (35 boards), run 2 of the 3 that the suite's noise floor and grid bar will be made from; no verdict, nothing published, nothing promoted.

# place-v2 grid run 2 (grid-place-v2-e7-aa2b)

- Evaluator e7, scorer p1; suite place-v2 (sha256 de7d9abe, release commit 9bf28c5); source grid packing.
- Tree: commit 1e1089b; `git status --porcelain -- eval` empty: True; eval/ equals the release commit's: True.
- Inner router pin: fr-keepout v21 at f5d8428 (budget 300.0 s, seed 0).
- Mean T2 0.597604 over 35 boards; clean 2 of 35; P0 fails 10; T0 fails 10; boards with shorts 3.
- Wall: 38.2 min from the first pre (2026-10-12 01:44:29) to the last post (2026-10-12 02:22:40); longest wave 2 (4.5 min).
- LOADED waves: none; marked before the wave: none. a wave is LOADED when a runs/state/load.tsv sample between its pre and post stamps or its post reading shows a 1-minute load above 21.4 (the task's 20, raised to place-v1's largest stored grid post reading 16.4 plus 5); a 1-minute load above 6 before a wave marks it.
- Closing checks failed: none (13 checks).
- no_grid_fit (placer status not ok; a result: P0 fails, T2 counts 0): 10: DasBlinkinput_Das_Blinkinput, ESP07-Breakout_ESP07-Breakout, LED_port-status_LED_port-status, LiPoSensor_lipo_sensor, Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M, NRC2016_z80, WeatherSpot_Weather_station_unit, clock_cb2, filament_extruder_extruder, phone_rtty_interface_phone_rtty_rev_b
- router_status_not_ok: 0
- router_rc_not_0: 0
- censored (time cap): 0
- scorer_error: 0
- evaluator_error: 0
- drc_report_at_cap (a DRC type at kicad-cli's report cap): 5: OpenHardwareExG_Shield_OpenHardwareExG_Shield, avr_frs_shield_avr_frs, bobc_matrix_clock, iCE40-IO_ICE40-IO_Rev_A, kitspace_120-channel-test-board
- Set aside: grid-place-v2-e7-aa2 (4 rows; LOADED waves ['1']; load before each wave {'1': 45.69}): informational: in no floor and no bar. Why: the lead's answer (b) on the bead, PLAN c20261012-012935: its wave 1 was LOADED, it stays at its rows, and run 2 is grid-place-v2-e7-aa2b.

| board | wave | P0 | T0 | T1 | T2 | T3 | clean | seconds |
|---|---|---|---|---|---|---|---|---|
| DasBlinkinput_Das_Blinkinput | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| ESP07-Breakout_ESP07-Breakout | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| FlashProgrammer_flash_programmer | 1 | ok | ok | 0 | 0.7801418439716312 | 2 | no | 262.3 |
| LED_port-status_LED_port-status | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| LiPoSensor_lipo_sensor | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| NRC2016_z80 | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| NavigationThing_NavigationThing | 2 | ok | ok | 3 | 0.7888888888888889 | 31 | no | 263.2 |
| NiMH-Charger_NiMH_Charger | 3 | ok | ok | 0 | 0.9111111111111111 | 0 | no | 132.4 |
| OpenHardwareExG_Shield_OpenHardwareExG_Shield | 3 | ok | ok | 0 | 0.6047120418848168 | 3 | no | 262.5 |
| PCB_small_halogen_replacement | 3 | ok | ok | 0 | 0.9807692307692307 | 0 | no | 44.5 |
| Photodiode_dethead | 3 | ok | ok | 0 | 1.0 | 8 | no | 35.5 |
| Prototyping_Workshop_Prototyping_PCB | 4 | ok | ok | 0 | 1.0 | 0 | yes | 37.4 |
| S4A-Mini-board_s4a-mini-board | 4 | ok | ok | 0 | 0.9807692307692307 | 0 | no | 36.4 |
| TMC261-stepstick_TMC261-stepstick-v1.1 | 4 | ok | ok | 0 | 0.6570247933884297 | 0 | no | 262.9 |
| ThinkerShield_ThinkerShield | 4 | ok | ok | 0 | 0.7466666666666666 | 13 | no | 260.0 |
| VariableGainAmplifier_AnalogFrontEnd | 5 | ok | ok | 1 | 0.6936936936936937 | 4 | no | 262.7 |
| WeatherSpot_Weather_station_unit | 5 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| avr_frs_shield_avr_frs | 5 | ok | ok | 4 | 1.0 | 12 | no | 12.3 |
| bee-light-measurement-matrix_bee-light-measurement-matrix | 5 | ok | ok | 0 | 0.9454545454545454 | 0 | no | 259.6 |
| bobc_matrix_clock | 6 | ok | ok | 0 | 0.41081081081081083 | 0 | no | 259.9 |
| bypass_crossmix_bypass_crossmix | 6 | ok | ok | 0 | 0.9918032786885246 | 0 | no | 109.2 |
| clock_cb2 | 6 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| fan_controller_fan_controller | 6 | ok | ok | 0 | 0.991304347826087 | 0 | no | 120.6 |
| filament_extruder_extruder | 7 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| iCE40-IO_ICE40-IO_Rev_A | 7 | ok | ok | 0 | 0.9074074074074074 | 1 | no | 260.9 |
| kitspace_120-channel-test-board | 7 | ok | ok | 0 | 0.40963855421686746 | 22 | no | 254.5 |
| kitspace_Driverino-Shield | 7 | ok | ok | 0 | 0.9473684210526316 | 3 | no | 245.9 |
| kitspace_Potentiometer_mount_16LED | 8 | ok | ok | 0 | 1.0 | 0 | yes | 10.4 |
| kitspace_USB-C-Screen-Adapter-LDR6023SS | 8 | ok | ok | 0 | 0.917910447761194 | 0 | no | 236.6 |
| newer-motor-controllers_stm32f407riser | 8 | ok | ok | 0 | 0.6666666666666667 | 0 | no | 259.7 |
| phone_rtty_interface_phone_rtty_rev_b | 8 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| rgb-strip-controller__autosave-rgb-strip | 9 | ok | ok | 0 | 0.6666666666666667 | 0 | no | 81.6 |
| shutter_Shutter_V4 | 9 | ok | ok | 0 | 0.9310344827586207 | 0 | no | 57.7 |
| wavegen_wavegen-alt | 9 | ok | ok | 0 | 0.9863013698630136 | 0 | no | 125.9 |
