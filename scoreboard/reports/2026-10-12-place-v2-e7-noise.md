A measurement: no line_gain verdict, no promotion, no champions.json change.

# place-v2 under e7: noise floor and grid bar (pcb-o1sv)

Suite place-v2 (35 real boards, suite file sha256 de7d9abe, release commit 9bf28c5), evaluator e7 (release fdd5eef) with placement scorer p1 (release c7abc45), inner router pin fr-keepout v21 at f5d8428 (300 s, seed 0), jobs 4 on 16 pinned cpus.
Rows: the 3 complete grid-packing runs of pcb-t27j as stored (grid-place-v2-e7-aa1, grid-place-v2-e7-aa2b, grid-place-v2-e7-aa3b); nothing was routed, placed or scored for this report. No reference run of place-v2.

## Floor
- Grid packing + the pin: SE of a difference of two mean T2s 0.001753 (from the run means: 0.001476); floor = max(2.5 x SE, .005) = 0.005000. The Gain rules use this floor.
- What it is made of: The floor is made of grid packing's 3 runs, in which 10 of the 35 boards have no placement (T2 0 and spread 0 by construction), so it holds no routing noise of those 10 boards.
- Information only (no floor is formed from it, no rule uses it): the SE over the 25 placed boards alone is 0.002454 (from the run means: 0.002066); their mean T2 over the 3 runs is 0.837846.
- The placement line's best: absent: place-v2 has no Referee runs of a placement or search version yet, so no second floor stands beside the grid's.
- Synthetic boards: none in place-v2.

## Bar
- Per board the mean T2 of the 3 runs; over the 35 boards the bar's mean T2 is 0.598462 (run means 0.598157, 0.597604, 0.599623).
- Boards with no grid fit (10, the same in each run; rows: P0 fails, T2 = 0, a T0 failure; none left out): DasBlinkinput_Das_Blinkinput, ESP07-Breakout_ESP07-Breakout, LED_port-status_LED_port-status, LiPoSensor_lipo_sensor, Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M, NRC2016_z80, WeatherSpot_Weather_station_unit, clock_cb2, filament_extruder_extruder, phone_rtty_interface_phone_rtty_rev_b.
- Clean boards by run: 3, 2, 2 of 35; clean in every run: 2 (Prototyping_Workshop_Prototyping_PCB, kitspace_Potentiometer_mount_16LED); clean status flips between runs: bypass_crossmix_bypass_crossmix.

## Runs
| run | mean T2 | P0 pass | T2 = 1 | clean | boards with shorts | router s | placer s | waves s | highest load (rows / recorder) | tree |
|---|---|---|---|---|---|---|---|---|---|---|
| grid-place-v2-e7-aa1 | 0.598157 | 25 of 35 | 5 | 3 | 3 | 4027.3 | 5.1 | 2251.0 | 6.3 / 5.12 | edbf028 |
| grid-place-v2-e7-aa2b | 0.597604 | 25 of 35 | 4 | 2 | 3 | 4151.0 | 5.0 | 2253.0 | 4.62 / 3.15 | 1e1089b |
| grid-place-v2-e7-aa3b | 0.599623 | 25 of 35 | 4 | 2 | 3 | 4095.0 | 5.0 | 2270.0 | 4.03 / 3.11 | 82a30c9 |
Longest router wall time on a board: 264.439 s (budget 300 s). Censored rows, scorer errors: none in the 3 runs.
- DRC report caps (199 per type, 499 for clearance), grid-place-v2-e7-aa1: 5 boards, types ['lib_footprint_issues', 'silk_over_copper', 'silk_overlap', 'text_height']; capped types of error severity: none.
- DRC report caps (199 per type, 499 for clearance), grid-place-v2-e7-aa2b: 5 boards, types ['lib_footprint_issues', 'silk_over_copper', 'silk_overlap', 'text_height']; capped types of error severity: none.
- DRC report caps (199 per type, 499 for clearance), grid-place-v2-e7-aa3b: 5 boards, types ['lib_footprint_issues', 'silk_over_copper', 'silk_overlap', 'text_height']; capped types of error severity: none.

## Noisy boards (12 of 35: T2 spread above 0 or a clean flip)
| board | run 1 | run 2 | run 3 | spread | clean flips |
|---|---|---|---|---|---|
| FlashProgrammer_flash_programmer | 0.7589 | 0.7801 | 0.7660 | 0.010834 | False |
| NavigationThing_NavigationThing | 0.7778 | 0.7889 | 0.8111 | 0.016973 | False |
| NiMH-Charger_NiMH_Charger | 0.9333 | 0.9111 | 0.9111 | 0.012830 | False |
| OpenHardwareExG_Shield_OpenHardwareExG_Shield | 0.6178 | 0.6047 | 0.6204 | 0.008415 | False |
| TMC261-stepstick_TMC261-stepstick-v1.1 | 0.6405 | 0.6570 | 0.6364 | 0.010933 | False |
| ThinkerShield_ThinkerShield | 0.7200 | 0.7467 | 0.7600 | 0.020367 | False |
| VariableGainAmplifier_AnalogFrontEnd | 0.7027 | 0.6937 | 0.6847 | 0.009009 | False |
| bypass_crossmix_bypass_crossmix | 1.0000 | 0.9918 | 0.9918 | 0.004732 | True |
| kitspace_120-channel-test-board | 0.4418 | 0.4096 | 0.4297 | 0.016231 | False |
| kitspace_Driverino-Shield | 0.9649 | 0.9474 | 0.9649 | 0.010129 | False |
| newer-motor-controllers_stm32f407riser | 0.6594 | 0.6667 | 0.6667 | 0.004184 | False |
| rgb-strip-controller__autosave-rgb-strip | 0.6667 | 0.6667 | 0.6923 | 0.014804 | False |
Boards that differ in P0, T1 or T3 only: iCE40-IO_ICE40-IO_Rev_A.
Largest shares of the run-to-run variance: ThinkerShield_ThinkerShield 22 percent; NavigationThing_NavigationThing 15 percent; kitspace_120-channel-test-board 14 percent; rgb-strip-controller__autosave-rgb-strip 12 percent; NiMH-Charger_NiMH_Charger 9 percent.

## Rows with T1 above 0: what the two DRC files show
| run | board | T1 | row: tiers.detail.shorts | routed_drc.json short items (kinds) | p0_drc.json short items | same items in p0_drc.json |
|---|---|---|---|---|---|---|
| grid-place-v2-e7-aa1 | NavigationThing_NavigationThing | 3 | {"net_contacts": 0, "netless_contacts": 6, "netless_bridges": 3, "kicad_short_violations": 2} | 2 {'other to pad': 2} | 2 | {"by_uuid": 2, "by_description": 2} |
| grid-place-v2-e7-aa1 | VariableGainAmplifier_AnalogFrontEnd | 1 | {"net_contacts": 0, "netless_contacts": 2, "netless_bridges": 1, "kicad_short_violations": 0} | 0 | 0 | {"by_uuid": 0, "by_description": 0} |
| grid-place-v2-e7-aa1 | avr_frs_shield_avr_frs | 4 | {"net_contacts": 0, "netless_contacts": 6, "netless_bridges": 4, "kicad_short_violations": 0} | 0 | 0 | {"by_uuid": 0, "by_description": 0} |
| grid-place-v2-e7-aa2b | NavigationThing_NavigationThing | 3 | {"net_contacts": 0, "netless_contacts": 6, "netless_bridges": 3, "kicad_short_violations": 2} | 2 {'other to pad': 2} | 2 | {"by_uuid": 2, "by_description": 2} |
| grid-place-v2-e7-aa2b | VariableGainAmplifier_AnalogFrontEnd | 1 | {"net_contacts": 0, "netless_contacts": 2, "netless_bridges": 1, "kicad_short_violations": 0} | 0 | 0 | {"by_uuid": 0, "by_description": 0} |
| grid-place-v2-e7-aa2b | avr_frs_shield_avr_frs | 4 | {"net_contacts": 0, "netless_contacts": 6, "netless_bridges": 4, "kicad_short_violations": 0} | 0 | 0 | {"by_uuid": 0, "by_description": 0} |
| grid-place-v2-e7-aa3b | NavigationThing_NavigationThing | 3 | {"net_contacts": 0, "netless_contacts": 6, "netless_bridges": 3, "kicad_short_violations": 2} | 2 {'other to pad': 2} | 2 | {"by_uuid": 2, "by_description": 2} |
| grid-place-v2-e7-aa3b | VariableGainAmplifier_AnalogFrontEnd | 1 | {"net_contacts": 0, "netless_contacts": 2, "netless_bridges": 1, "kicad_short_violations": 0} | 0 | 0 | {"by_uuid": 0, "by_description": 0} |
| grid-place-v2-e7-aa3b | avr_frs_shield_avr_frs | 4 | {"net_contacts": 0, "netless_contacts": 6, "netless_bridges": 4, "kicad_short_violations": 0} | 0 | 0 | {"by_uuid": 0, "by_description": 0} |
Short items = violations of type shorting_items or tracks_crossing.
Where routed_drc.json holds 0 short items and T1 is above 0, the T1 is the scorer's own count stored in the row (tiers.detail.shorts), not a KiCad DRC item: the two files do not show which items it is.

## Load
Rule: no run is dropped for load: the 3 runs are whole by pcb-t27j's rules (no LOADED wave); a wave whose 1-minute load was above 6 before it started is marked.
- grid-place-v2-e7-aa1: marked waves none; the recorder's own marked flags none (agree: True); LOADED waves in its run report: none; hold readings before starts: 0; load before its waves 0.37 to 4.71.
- grid-place-v2-e7-aa2b: marked waves none; the recorder's own marked flags none (agree: True); LOADED waves in its run report: none; hold readings before starts: 0; load before its waves 0.16 to 2.9.
- grid-place-v2-e7-aa3b: marked waves none; the recorder's own marked flags none (agree: True); LOADED waves in its run report: none; hold readings before starts: 0; load before its waves 0.4 to 2.94.
- grid-place-v2-e7-aa1: rows that ended above 6 in an unmarked wave: kitspace_USB-C-Screen-Adapter-LDR6023SS (6.3).
- grid-place-v2-e7-aa2 (4 rows on disk): set aside by pcb-t27j: in no number of this report.
- grid-place-v2-e7-aa3 (8 rows on disk): set aside by pcb-t27j: in no number of this report.

## Checks of rule R4 (each held before a file was written)
- rows_35_per_run_ids_one_for_one_with_the_suite: held
- suite_file_sha256_is_the_released_one_in_each_run: held
- every_row_evaluator_e7_scorer_p1: held
- pin_fr_keepout_v21_f5d8428_300_s_seed_0: held
- each_run_mean_T2_is_the_bead_number_and_its_report: held
- run_reports_same_run_no_failed_check_no_LOADED_wave: held
- run_3_clean_2_P0_fails_10: held
- no_fit_boards_10_and_the_same_in_the_3_runs: held
- a_P0_fail_row_has_T2_0_and_fails_T0: held
- tree_eval_equals_9bf28c5_but_for_RELEASES: held
- each_run_tree_record_9_waves_eval_as_released: held

## Rules
Fixed at 2026-10-12 05:25:15 (sha256 f89e99c40938, runs/referee/place-v2-noise/rules.json), before this tool read a row. Known before: the run reports of pcb-t27j had shown each run's rows, mean T2 and clean count, and diff_runs.py which boards differ between two runs; no spread, SE, floor or bar had been computed on place-v2 before the rules were fixed.
- R1 (the lead, bead pcb-o1sv). Arithmetic unchanged from noise_place_p1.py: the table, noise_e5.group_stats, a board is noisy if its T2 spread over the 3 runs is above 0 or its clean status flipped, SE of a difference of two mean T2s over the 35 boards (all real), floor = max(2.5 x SE, 0.005). The tool changes the suite, the run names and the labels only. place-v1's tool had the placement line's best beside the grid: place-v2 has no such Referee runs yet, so that side is absent and the report says so.
- R2. Bar = per board the mean T2 of the 3 runs. A board with no grid fit (10 boards in each run) is a row: P0 fails, T2 = 0, a T0 failure. No row is left out or weighted for its value.
- R3. No run is dropped for load: the 3 runs are whole by pcb-t27j's rules. The report lists per run the waves marked (a 1-minute load above 6 before the start).
- R4. Checks before any file is written; one that fails stops the step with a note on the bead and nothing published: 35 rows per run, ids one for one with eval/suites/place-v2.json; every row evaluator e7, scorer p1, the pin fr-keepout v21 at f5d8428, 300 s, seed 0; each run's mean T2 equal to its report (.598157, .597604, .599623); clean 2 of 35 and P0 fails 10 in run 3; the 10 no-fit boards the same in the 3 runs; eval/ of the tree equal to 9bf28c5's but for eval/RELEASES.
- R5. The report says in one sentence what the floor is made of: grid packing's runs, in which 10 of 35 boards have no placement (T2 0 and spread 0 by construction), so it holds no routing noise of those 10 boards. Beside it, as information only, the SE over the 25 placed boards alone.
- Referee, where the bead leaves a reading open (fixed with the rules, before the first read):
- a. No-fit board = a row whose placer status is not ok (the run reports' reading). Placed boards (R5) = the suite's boards that are no-fit in no run; their SE is noise_e5.group_stats on those ids alone. It is information: no floor is formed from it and no rule uses it.
- b. 'Equal to its report' (R4) = equal to the bead's 6-decimal number and to mean_T2 in the stored run report; the run report must name the same run id, list no failed check and no LOADED wave, and agree on clean and P0 fails.
- c. 'eval/ of the tree' (R4) = the tree this tool runs in (git diff --name-only 9bf28c5 -- eval names at most eval/RELEASES; git status --porcelain -- eval is empty) and each run's tree record (9 waves, each with eval/ equal to the release commit's and a clean eval/ status).
- d. Marked waves (R3) = noise_place_p1.recorder's reading of the wave recorder's 'before' lines (1-minute load above 6); the recorder's own marked flags stand beside it. A difference between the two is shown, not a stop.
- e. A censored row (router status timeout) or an error row stops the step, as in noise_place_p1.load_run: R2 and the censoring rule would then disagree, and the lead decides.

## Files
- Noise file: scoreboard/noise/e7-place-v2.json
- Bar (per board the mean T2 of the grid's 3 runs): scoreboard/baselines/grid-e7-place-v2.json
- scoreboard/champions.json and scoreboard/evaluated.txt are unchanged: the place-v1 publish touched neither (commits 12170cd under p1 and d860563 under e7; champions.json has no place-v1 entry), so place-v2 gets no entry; the bar is in scoreboard/baselines/ only.
- Generator: scoreboard/tools/noise_place_v2_e7.py
