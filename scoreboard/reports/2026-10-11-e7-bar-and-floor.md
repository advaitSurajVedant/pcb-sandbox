# e7 floors, bar of the champion fr-keepout@v21 and reference rows (pcb-cead; release e7 step 3, 2026-10-11)

Referee, evaluator e7 (release commit fdd5eef). Built by scoreboard/tools/compose_e7.py, noise_e7.py and rows_e7.py from rows that existed before this step: no board was routed here. This step holds no verdict on any version, no promote decision and no hidden-test run. fr-keepout@v21 (router f5d8428) is the champion by its e5 verdict (line_gain yes, scoreboard/reports/2026-10-10-fr-keepout-v21-e5.json) and the hidden test's yes (promote-fr-keepout-v21, not-worse).

## What these rows are

- Composed runs stand in for the 3 A/A runs by letter A of the pad-model request (comms/rfc/2026-10-11-pad-model-drill-offset.md, accepted 2026-10-11): composed run N = the rows of fresh run N on pcbench__prog-cc-100mA_prog-cc-100mA and pcbench__badge2016_Badge_init + on each of the other 54 dev-v2 boards the row of stored run fr-keepout@v21-e6-aaN scored again under e7; on dev-v1 all 97 rows are stored rows scored again. N was written down before the fresh job was launched (runs/referee/e7-fresh/numbering.json).
- eval/baselines/publish.status calls the 2-board fresh runs "informational (canary gate skipped or board subset)": no fresh run is a suite run by itself; only the composed runs are read here.
- On 54 of dev-v2's 56 boards and on all 97 dev-v1 boards the e7 floor is e6's routing scored again (no new routes); only 2 dev-v2 boards have fresh routes. The spread of a board scored again is the spread of the same three routed boards as under e6, read by the e7 scorer.
- E0 is met for the tier vector only: the re-score keeps each board's whole tier vector (tiers-full.json) and not KiCad's DRC JSON (pcb-37dp).

## Checks replaced (rule R2 of the task)

- Job record of the run (status done, rc 0, router commit): a composed run has no job. Replaced by the records of the stored routing run and of the fresh run (both done, rc 0, router f5d8428, nothing censored; checked by compose_e7.py, carried in runs/referee/e7-step3/composed-record.json). Wall time, CPU time and load of a run are the stored routing run's.
- compare.aggregate of the rows = the run's stored summary aggregate: a composed summary's aggregate is computed by compose_e7.py from the same rows, so here the check cannot fail. Replaced, per row scored again, by its table.json row (exit 0, evaluator e7, cap 200, the three sha_ok flags true), the child's input and routed sha256 equal to the stored row's, and the child's tier vector equal to tiers-full.json on T0 to T5, clean_pass and flags; per fresh row by the fresh run's own results.jsonl row (evaluator e7, the stored row's input).
- eval_commit of each run = the release commit: the composed summary carries the fresh run's eval_commit. For the rows scored again it is replaced by the re-score table's head: eval/ there differs from fdd5eef in eval/RELEASES only and git status of eval/ was empty.
- Canary gate of the run: the composed summary carries the gate of fresh run N (the e7 scorer's gate); a re-score runs no gate of its own.
- cpu.json per board: not replaced. Each composed board folder links to the folder of the routing run that made the board, so CPU time, wall time, start, end and load are the routing's own (2026-10-10 for a row scored again, 2026-10-11 for a fresh row).
- Reference rows, 'only a row that was an error row under e5 may differ from its e5 row': an e6 fact (e6 changed the prune cap only). Under e7 the pad model may move any board with an offset pad, so the rows that differ from their e6 row are listed in section 'e6 to e7' and are not a stop.

## Floors and bar

Floor = max(2.5 x SE, 0.005); SE = sqrt(2 x sum of the boards' T2 variances over the 3 runs) / n. Details and the noisy boards: scoreboard/reports/2026-10-11-e7-noise-floor.md.

| suite, group | boards | bar = mean T2 of 3 runs | run means | SE | noise floor | clean per run | clean in all 3 | noisy boards | clean flips | T0 failures | error rows | shorts (worst run) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev-v2, real | 56 | 0.95123 | 0.95264, 0.94992, 0.95113 | 0.002058 | 0.005145 | 16, 18, 18 | 16 | 14 | 3 | 0 | 0 | 0 |
| dev-v1, real | 7 | 0.98287 | 0.98287, 0.98287, 0.98287 | 0.0 | 0.005 | 6, 6, 6 | 6 | 0 | 0 | 0 | 0 | 0 |
| dev-v1, synthetic | 90 | 1.00000 | 1.00000, 1.00000, 1.00000 | 0.0 | 0.005 | 90, 90, 90 | 90 | 0 | 0 | 0 | 0 | 0 |

Noisy boards on dev-v2 (scoreboard/noise/e7-dev-v2.json): pcbench__4_digit_hex_display_4_digit_display, pcbench__NRC2016_usb_sio, pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield, pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator, pcbench__ThinkerShield_ThinkerShield, pcbench__cat-trainer_teensy_base_pcb, pcbench__deskbot_breakout, pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__karabas-nano_karabas-nano-revB, pcbench__kitspace_120-channel-test-board, pcbench__kitspace_BalthazarKeyboard3-keycaps, pcbench__kitspace_dropbot-front-panel, pcbench__srambo_1_srambo_1, pcbench__wavegen_waveform-generator.

Notes that go with the bar:

- the 3 runs are composed (compose_e7.py): on dev-v2 the 2 boards with an offset pad have fresh routes under e7 and the other 54 rows are the stored e6 A/A boards scored again; on dev-v1 all 97 rows are stored boards scored again (letter A of the pad-model request).
- a load window lies inside the routing of stored run aa2 on dev-v2 (scoreboard/noise/e6-dev-v2.json and e7-dev-v2.json load_window; pcb-y6d): a cost of the load is neither shown nor ruled out; composed run 2 carries that routing and stays in the floor and in the bar (as under e6).

## Reference: plain Freerouting 2.4.1, e7 re-score of its e5 run (no run under e7)

| suite, group | boards | mean T2 under e7 | clean | T0 failures | shorts | rows that differ from the e6 row |
|---|---|---|---|---|---|---|
| dev-v2, real | 56 | 0.88918 | 10 | 0 | 15 on 2 boards | 0 |
| dev-v1, real | 7 | 0.89949 | 4 | 0 | 0 on 0 boards | 0 |
| dev-v1, synthetic | 90 | 0.98981 | 83 | 0 | 0 on 0 boards | 0 |
- dev-v2: the reference is ahead of the bar on 1 boards ['pcbench__kitspace_PSLab'] and behind on 22 (rule: difference above max(0.03, 3 x the champion's spread); one run against a 3-run mean: a lead, not a verdict).
- dev-v1: the reference is ahead of the bar on 0 boards  and behind on 10 (rule: difference above max(0.03, 3 x the champion's spread); one run against a 3-run mean: a lead, not a verdict).

## Time cap and DRC report cap

- dev-v2, champion: boards at or over 300 s per run [0, 0, 0], censored 0; kicad-cli's cap (199 per type, 499 for clearance) reached on 13 boards {'lib_footprint_issues': 6, 'silk_over_copper': 8, 'silk_overlap': 1, 'solder_mask_bridge': 2, 'text_height': 1}; T3 is a lower bound on 2 ['pcbench__badge2016_Badge_init', 'pcbench__karabas-nano_karabas-nano-revB']; unconnected, short, clearance or crossing capped: none.
- dev-v1, champion: boards at or over 300 s per run [0, 0, 0], censored 0; kicad-cli's cap (199 per type, 499 for clearance) reached on 1 boards {'lib_footprint_issues': 1}; T3 is a lower bound on 0 ; unconnected, short, clearance or crossing capped: none.

## e6 to e7

The same stored routed board under e6 (its stored row) and under e7 (scored again), compared on T0_integrity_ok, T1_shorts, T2_legal_completion, T3_drc_errors, T4_constraint_violations, T5_wl_ratio, T5_vias, clean_pass, flags. Boards the pad-model request (comms/rfc/2026-10-11-pad-model-drill-offset.md) named: dev-v2 pcbench__prog-cc-100mA_prog-cc-100mA, pcbench__badge2016_Badge_init; dev-v1 none.

| suite | run (stored) | rows | rows that differ | boards | not named by the request |
|---|---|---|---|---|---|
| dev-v2 | 1 (fr-keepout@v21-e6-aa1) | 56 | 1 | pcbench__prog-cc-100mA_prog-cc-100mA | - |
| dev-v2 | 2 (fr-keepout@v21-e6-aa2) | 56 | 1 | pcbench__prog-cc-100mA_prog-cc-100mA | - |
| dev-v2 | 3 (fr-keepout@v21-e6-aa3) | 56 | 1 | pcbench__prog-cc-100mA_prog-cc-100mA | - |
| dev-v1 | 1 (fr-keepout@v21-e6-aa1) | 97 | 0 | - | - |
| dev-v1 | 2 (fr-keepout@v21-e6-aa2) | 97 | 0 | - | - |
| dev-v1 | 3 (fr-keepout@v21-e6-aa3) | 97 | 0 | - | - |

- dev-v2 run 1 pcbench__prog-cc-100mA_prog-cc-100mA: e6 {'T2_legal_completion': 0.9848484848484849, 'T3_drc_errors': 2, 'clean_pass': False, 'flags': ['T2', 'T3']} -> e7 {'T2_legal_completion': 1.0, 'T3_drc_errors': 0, 'clean_pass': True, 'flags': []}
- dev-v2 run 2 pcbench__prog-cc-100mA_prog-cc-100mA: e6 {'T2_legal_completion': 0.9848484848484849, 'T3_drc_errors': 2, 'clean_pass': False, 'flags': ['T2', 'T3']} -> e7 {'T2_legal_completion': 1.0, 'T3_drc_errors': 0, 'clean_pass': True, 'flags': []}
- dev-v2 run 3 pcbench__prog-cc-100mA_prog-cc-100mA: e6 {'T2_legal_completion': 0.9848484848484849, 'T3_drc_errors': 2, 'clean_pass': False, 'flags': ['T2', 'T3']} -> e7 {'T2_legal_completion': 1.0, 'T3_drc_errors': 0, 'clean_pass': True, 'flags': []}
- dev-v2 reference: 0 rows differ from their e6 row.
- dev-v1 reference: 0 rows differ from their e6 row.
- On dev-v2 the bar does not use the stored boards of the 2 named boards scored again: it takes their fresh routes (the rule). The lines above show those stored boards as a check beside.

place-v1 (step 2 of pcb-cead: the stored p1 runs' boards scored again, composed by scoreboard/tools/compose_place_e7.py; compared on T0..T5, clean_pass and flags). The request named PWRmeter_PWMeter on place-v1 and predicted that no key moves there.

| suite | run (stored) | rows | scored again | rows that differ | boards | not named by the request |
|---|---|---|---|---|---|---|
| place-v1 | grid-place-v1-p1-aa1-e7 (grid-place-v1-p1-aa1) | 34 | 26 | 0 | - | - |
| place-v1 | grid-place-v1-p1-aa2-e7 (grid-place-v1-p1-aa2) | 34 | 26 | 0 | - | - |
| place-v1 | grid-place-v1-p1-aa3-e7 (grid-place-v1-p1-aa3) | 34 | 26 | 0 | - | - |
| place-v1 | placement-v4-place-v1-p1-e7 (placement-v4-place-v1-p1) | 34 | 34 | 0 | - | - |
| place-v1 | placement-v4-place-v1-p1-aa2-e7 (placement-v4-place-v1-p1-aa2) | 34 | 34 | 0 | - | - |
| place-v1 | placement-v4-place-v1-p1-aa3-e7 (placement-v4-place-v1-p1-aa3) | 34 | 34 | 0 | - | - |
| place-v1 | joint-search-v2-place-v1-p1-e7 (joint-search-v2-place-v1-p1) | 34 | 34 | 0 | - | - |
| place-v1 | joint-search-v2-place-v1-p1-rr-e7 (joint-search-v2-place-v1-p1-rr) | 8 | 8 | 0 | - | - |

Rows not scored again on place-v1 are the grid's stored rows with no routed board (no placement, or a P0 failure): they have no tier vector to score and stay rows with T2 = 0 (the place-v1 rule).

place-v1's floor, bar and line_gain reports under e7: scoreboard/reports/2026-10-11-place-v1-e7-noise.md, 2026-10-11-placement-v4-vs-grid-place-v1-e7.md, 2026-10-11-joint-search-v2-place-v1-e7.md.

## Checks that passed before publishing

- Every composed run: evaluator e7 at fdd5eef, publish.status e7, canary gate complete, router f5d8428, row count; see 'Checks replaced' for what stands in for a job record and a stored aggregate.
- Bar rows equal scoreboard/noise/e7-<suite>.json board by board (T2 per run, mean, spread, clean).
- Group means recomputed from the three runs' rows equal the noise file's to 5 decimals: dev-v2 real 0.95123, dev-v1 real 0.98287, dev-v1 synthetic 1.00000.
- Reference: each pair scored again has the e5 row's input and routed sha256, exit 0, evaluator e7, cap 200 and the three sha_ok flags; eval/ at the re-score differs from fdd5eef in eval/RELEASES only.

## Files

- scoreboard/baselines/fr-keepout-v21-e7-dev-v2.json, scoreboard/baselines/freerouting-2.4.1-e7-dev-v2.json, scoreboard/noise/e7-dev-v2.json
- scoreboard/baselines/fr-keepout-v21-e7-dev-v1.json, scoreboard/baselines/freerouting-2.4.1-e7-dev-v1.json, scoreboard/noise/e7-dev-v1.json
- scoreboard/champions.json: evaluator e7; dev-v2 and dev-v1 name fr-keepout@v21 with these files; the e6 block is under previous; smoke-v1 is not touched.
- scoreboard/reports/2026-10-11-e7-bar-and-floor.json: the numbers of this report.
