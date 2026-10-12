ONE RUN, NO FLOOR AND NO BAR YET: grid packing on place-v2 (35 boards), run 3 of the 3 that the suite's noise floor and grid bar will be made from; no verdict, nothing published, nothing promoted.

# place-v2 grid run 3 (grid-place-v2-e7-aa3b)

- Evaluator e7, scorer p1; suite place-v2 (sha256 de7d9abe, release commit 9bf28c5); source grid packing.
- Tree: commit 82a30c9; `git status --porcelain -- eval` empty: True; eval/ equals the release commit's: True.
- Inner router pin: fr-keepout v21 at f5d8428 (budget 300.0 s, seed 0).
- Mean T2 0.599623 over 35 boards; clean 2 of 35; P0 fails 10; T0 fails 10; boards with shorts 3.
- Wall: 39.7 min from the first pre (2026-10-12 04:04:08) to the last post (2026-10-12 04:43:50); longest wave 3 (4.62 min).
- LOADED waves: none; marked before the wave: none. a wave is LOADED when a runs/state/load.tsv sample between its pre and post stamps or its post reading shows a 1-minute load above 21.4 (the task's 20, raised to place-v1's largest stored grid post reading 16.4 plus 5); a 1-minute load above 6 before a wave marks it.
- Closing checks failed: none (16 checks).
- Start rule: PLAN c20261012-034952 (the bead's note, fixed before this run's data; it replaces 'a LOADED wave stops the run'): (1) a wave starts only at a 1-minute load under 6 with nothing of the run running (readings about every 2 min; 10 min without one is a refused start; 3 refused starts in a row end the step); (2) a LOADED wave does not stop the run: its rows are set aside unread and the wave is routed again once after wave 9; (3) the run is not whole if a repeat is LOADED again or more than 3 of the 9 waves were LOADED; LOADED keeps its definition and its limit. Refused starts: 0; repeated waves: none.
- Each wave (start to end; 1-minute load before and after; hold readings before the start; load-file samples inside it and in the gap after it; LOADED): 1: 04:04:08 to 04:08:33, 0.4 and 1.22, holds 0, samples [1.39], no; 2: 04:08:40 to 04:13:08, 1.03 and 1.32, holds 0, samples none, no; 3: 04:13:31 to 04:18:08, 1.16 and 1.37, holds 0, samples [1.37], no; 4: 04:18:27 to 04:22:59, 1.1 and 2.3, holds 0, samples none, no; 5: 04:23:15 to 04:27:41, 1.73 and 1.97, holds 0, samples none, no; 6: 04:27:49 to 04:32:11, 1.82 and 1.47, holds 0, samples [3.78], no; 7: 04:32:16 to 04:36:46, 1.35 and 3.11, holds 0, samples none, no; 8: 04:36:53 to 04:41:17, 2.94 and 2.1, holds 0, samples [2.76], no; 9: 04:41:44 to 04:43:50, 1.51 and 1.98, holds 0, samples none, no.
- no_grid_fit (placer status not ok; a result: P0 fails, T2 counts 0): 10: DasBlinkinput_Das_Blinkinput, ESP07-Breakout_ESP07-Breakout, LED_port-status_LED_port-status, LiPoSensor_lipo_sensor, Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M, NRC2016_z80, WeatherSpot_Weather_station_unit, clock_cb2, filament_extruder_extruder, phone_rtty_interface_phone_rtty_rev_b
- router_status_not_ok: 0
- router_rc_not_0: 0
- censored (time cap): 0
- scorer_error: 0
- evaluator_error: 0
- drc_report_at_cap (a DRC type at kicad-cli's report cap): 5: OpenHardwareExG_Shield_OpenHardwareExG_Shield, avr_frs_shield_avr_frs, bobc_matrix_clock, iCE40-IO_ICE40-IO_Rev_A, kitspace_120-channel-test-board
- Set aside: grid-place-v2-e7-aa2 (4 rows; LOADED waves ['1']; load before each wave {'1': 45.69}): informational: in no floor and no bar. Why: the lead's answer (b) on the bead, PLAN c20261012-012935: its wave 1 was LOADED, it stays at its rows, and run 2 is grid-place-v2-e7-aa2b.
- Set aside: grid-place-v2-e7-aa3 (8 rows; LOADED waves ['2']; load before each wave {'1': 1.34, '2': 4.77}): informational: in no floor and no bar. Why: the lead's rule 1 on the bead (PLAN c20261012-012935): its wave 2 turned LOADED, the run was stopped at that wave, and run 3 is taken again as grid-place-v2-e7-aa3b.

| board | wave | P0 | T0 | T1 | T2 | T3 | clean | seconds |
|---|---|---|---|---|---|---|---|---|
| DasBlinkinput_Das_Blinkinput | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| ESP07-Breakout_ESP07-Breakout | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| FlashProgrammer_flash_programmer | 1 | ok | ok | 0 | 0.7659574468085106 | 2 | no | 262.5 |
| LED_port-status_LED_port-status | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| LiPoSensor_lipo_sensor | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| NRC2016_z80 | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| NavigationThing_NavigationThing | 2 | ok | ok | 3 | 0.8111111111111111 | 32 | no | 262.1 |
| NiMH-Charger_NiMH_Charger | 3 | ok | ok | 0 | 0.9111111111111111 | 0 | no | 109.3 |
| OpenHardwareExG_Shield_OpenHardwareExG_Shield | 3 | ok | ok | 0 | 0.6204188481675392 | 4 | no | 262.9 |
| PCB_small_halogen_replacement | 3 | ok | ok | 0 | 0.9807692307692307 | 0 | no | 44.4 |
| Photodiode_dethead | 3 | ok | ok | 0 | 1.0 | 8 | no | 35.4 |
| Prototyping_Workshop_Prototyping_PCB | 4 | ok | ok | 0 | 1.0 | 0 | yes | 38.5 |
| S4A-Mini-board_s4a-mini-board | 4 | ok | ok | 0 | 0.9807692307692307 | 0 | no | 38.3 |
| TMC261-stepstick_TMC261-stepstick-v1.1 | 4 | ok | ok | 0 | 0.6363636363636364 | 0 | no | 263.3 |
| ThinkerShield_ThinkerShield | 4 | ok | ok | 0 | 0.76 | 14 | no | 264.6 |
| VariableGainAmplifier_AnalogFrontEnd | 5 | ok | ok | 1 | 0.6846846846846847 | 4 | no | 264.1 |
| WeatherSpot_Weather_station_unit | 5 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| avr_frs_shield_avr_frs | 5 | ok | ok | 4 | 1.0 | 12 | no | 12.7 |
| bee-light-measurement-matrix_bee-light-measurement-matrix | 5 | ok | ok | 0 | 0.9454545454545454 | 0 | no | 259.5 |
| bobc_matrix_clock | 6 | ok | ok | 0 | 0.41081081081081083 | 0 | no | 259.8 |
| bypass_crossmix_bypass_crossmix | 6 | ok | ok | 0 | 0.9918032786885246 | 0 | no | 108.1 |
| clock_cb2 | 6 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| fan_controller_fan_controller | 6 | ok | ok | 0 | 0.991304347826087 | 0 | no | 120.0 |
| filament_extruder_extruder | 7 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| iCE40-IO_ICE40-IO_Rev_A | 7 | ok | ok | 0 | 0.9074074074074074 | 3 | no | 205.9 |
| kitspace_120-channel-test-board | 7 | ok | ok | 0 | 0.42971887550200805 | 24 | no | 259.4 |
| kitspace_Driverino-Shield | 7 | ok | ok | 0 | 0.9649122807017544 | 0 | no | 248.4 |
| kitspace_Potentiometer_mount_16LED | 8 | ok | ok | 0 | 1.0 | 0 | yes | 9.9 |
| kitspace_USB-C-Screen-Adapter-LDR6023SS | 8 | ok | ok | 0 | 0.917910447761194 | 0 | no | 238.4 |
| newer-motor-controllers_stm32f407riser | 8 | ok | ok | 0 | 0.6666666666666667 | 0 | no | 262.3 |
| phone_rtty_interface_phone_rtty_rev_b | 8 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| rgb-strip-controller__autosave-rgb-strip | 9 | ok | ok | 0 | 0.6923076923076923 | 0 | no | 87.5 |
| shutter_Shutter_V4 | 9 | ok | ok | 0 | 0.9310344827586207 | 0 | no | 57.0 |
| wavegen_wavegen-alt | 9 | ok | ok | 0 | 0.9863013698630136 | 0 | no | 124.4 |
