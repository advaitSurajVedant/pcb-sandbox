# e5 champion rows and reference baseline rows (pcb-2mc step 4, 2026-10-10)

Referee, evaluator e5 (release commit 55827e7, eval tree 716d345). Built by scoreboard/tools/rows_e5.py from stored rows only: nothing was routed or re-scored.

- Champion: fr-keepout@v16 (router 20c48ec), runs fr-keepout@v16-e5-aa1, fr-keepout@v16-e5-aa2, fr-keepout@v16-e5-aa3. Per board the bar is the mean T2 of its 3 runs.
- Reference baseline: plain Freerouting 2.4.1, run freerouting-2.4.1-e5-aa1. ONE run: no spread and no floor of its own.
- No promote decision, no line_gain verdict and no hidden-test run in this step. The champion does not change.

## Group means and clean counts

| suite, group | boards | champion mean T2 (bar) | champion run means | champion clean per run | clean in all 3 | reference T2 (1 run) | reference clean | reference T0 failures | reference shorts |
|---|---|---|---|---|---|---|---|---|---|
| dev-v2, real | 56 | 0.93022 | 0.93078, 0.92940, 0.93050 | 12, 13, 13 | 12 | 0.87260 | 10 | 1 | 15 on 2 boards |
| dev-v1, real | 7 | 0.92333 | 0.92333, 0.92333, 0.92333 | 5, 5, 5 | 5 | 0.89949 | 4 | 0 | 0 on 0 boards |
| dev-v1, synthetic | 90 | 0.99947 | 1.00000, 0.99921, 0.99921 | 90, 89, 89 | 89 | 0.98981 | 83 | 0 | 0 on 0 boards |

Champion: T0 failures dev-v2 0, dev-v1 0; shorts (worst of 3 runs) dev-v2 0, dev-v1 0; error rows dev-v2 0, dev-v1 0.
T0 failures follow the evaluator's board rule (eval/compare.board_value): integrity failed, or the row is flagged copy or error. An error row has no T1, T2 or T3 and counts T2 = 0 in the mean.
- Reference, dev-v2 real: T0 failed on ['pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4']; shorts on ['pcbench__Aleste-520EX_aleste', 'pcbench__tiny-8088_Computer']; T1 not measured on ['pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4']; evaluator errors {'pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4': 'DRCError: legal-completion pruning did not converge'}.

## Boards where the reference is ahead of the champion

Rule: reference T2 minus champion T2 (mean of 3) is more than max(0.03, 3 x the champion's spread on that board). One reference run against a 3-run mean: a lead for the builder, not a verdict.

- dev-v2: 3 boards (the champion is ahead by the same rule on 18).
  - pcbench__kitspace_PSLab: reference 0.88201, champion 0.75320 (spread 0.00341), diff +0.12881, threshold 0.03000; reference T0 ok True, shorts 0, clean False; champion clean in 0 of 3.
  - pcbench__wavegen_waveform-generator: reference 0.91096, champion 0.84475 (spread 0.00395), diff +0.06621, threshold 0.03000; reference T0 ok True, shorts 0, clean False; champion clean in 0 of 3.
  - pcbench__kitspace_120-channel-test-board: reference 0.55020, champion 0.50736 (spread 0.01159), diff +0.04284, threshold 0.03478; reference T0 ok True, shorts 0, clean False; champion clean in 0 of 3.
- dev-v1: 0 boards (the champion is ahead by the same rule on 9).

## Time cap (300 s per board)

- dev-v2: champion boards at or over 300 s per run [0, 0, 0], censored 0; reference at or over 300 s 0 , censored 0 .
- dev-v1: champion boards at or over 300 s per run [0, 0, 0], censored 0; reference at or over 300 s 0 , censored 0 .

## DRC report cap (kicad-cli: 199 per type, 499 for clearance)

- dev-v2, champion: drc_capped on 13 boards {'lib_footprint_issues': 6, 'silk_over_copper': 8, 'silk_overlap': 1, 'solder_mask_bridge': 2, 'text_height': 1}; t3_lower_bound on 2 ['pcbench__badge2016_Badge_init', 'pcbench__karabas-nano_karabas-nano-revB']; unconnected, short or clearance types capped: none.
- dev-v2, reference: drc_capped on 13 boards {'lib_footprint_issues': 6, 'silk_over_copper': 8, 'silk_overlap': 1, 'solder_mask_bridge': 4, 'text_height': 1}; t3_lower_bound on 4 ['pcbench__badge2016_Badge_init', 'pcbench__karabas-nano_karabas-nano-revB', 'pcbench__kitspace_120-channel-test-board', 'pcbench__kitspace_dropbot-front-panel']; unconnected, short or clearance types capped: none.
- dev-v1, champion: drc_capped on 1 boards {'lib_footprint_issues': 1}; t3_lower_bound on 0 ; unconnected, short or clearance types capped: none.
- dev-v1, reference: drc_capped on 1 boards {'lib_footprint_issues': 1}; t3_lower_bound on 0 ; unconnected, short or clearance types capped: none.

Every row of the four files carries drc_capped and t3_lower_bound. Where t3_lower_bound is true, T3 is a lower bound; T1 and T2 are exact unless a type is listed as capped above.

## Runs

- dev-v2 fr-keepout@v16-e5-aa1: wall 4410.0 s, CPU 6048.2 s, load at end [1.41, 1.67, 1.92], CPUs ['0-7,16-23'], canary gate 20 of 20.
- dev-v2 fr-keepout@v16-e5-aa2: wall 4394.1 s, CPU 6041.5 s, load at end [7.01, 22.75, 17.25], CPUs ['0-7,16-23'], canary gate 20 of 20.
- dev-v2 fr-keepout@v16-e5-aa3: wall 4333.0 s, CPU 6003.9 s, load at end [1.61, 1.69, 1.86], CPUs ['0-7,16-23'], canary gate 20 of 20.
- dev-v2 freerouting-2.4.1-e5-aa1: wall 2974.9 s, CPU 3964.9 s, load at end [1.55, 1.52, 1.87], CPUs ['0-7,16-23'], canary gate 20 of 20.
- dev-v1 fr-keepout@v16-e5-aa1: wall 983.1 s, CPU 1074.4 s, load at end [1.24, 1.29, 1.49], CPUs ['0-7,16-23'], canary gate 20 of 20.
- dev-v1 fr-keepout@v16-e5-aa2: wall 981.6 s, CPU 1075.6 s, load at end [3.12, 4.76, 3.93], CPUs ['0-7,16-23'], canary gate 20 of 20.
- dev-v1 fr-keepout@v16-e5-aa3: wall 960.0 s, CPU 1050.3 s, load at end [1.42, 1.44, 1.48], CPUs ['0-7,16-23'], canary gate 20 of 20.
- dev-v1 freerouting-2.4.1-e5-aa1: wall 684.8 s, CPU 772.3 s, load at end [1.61, 4.52, 5.18], CPUs ['0-7,16-23'], canary gate 20 of 20.

## Checks that passed before publishing

- eval/compare.py and eval/baselines/publish.py are unchanged since the release commit.
- Every run: evaluator e5 at 55827e7, publish.status e5, canary gate complete, job record done with rc 0, router commit as expected, row count, compare.aggregate of the rows equal to the stored summary aggregate.
- Champion rows equal scoreboard/noise/e5-<suite>.json board by board (T2 per run, mean, spread, clean).
- Champion group means from the three runs' rows equal the mean of the noise file's run means to 5 decimals: dev-v2 real 0.93022, dev-v1 real 0.92333, dev-v1 synthetic 0.99947.
- Reference rows rebuild the run summary byte for byte (summary_sha256).

## Files

- scoreboard/baselines/fr-keepout-v16-e5-dev-v2.json, scoreboard/baselines/freerouting-2.4.1-e5-dev-v2.json
- scoreboard/baselines/fr-keepout-v16-e5-dev-v1.json, scoreboard/baselines/freerouting-2.4.1-e5-dev-v1.json
- scoreboard/champions.json: evaluator e5; dev-v2 and dev-v1 point at these files; the e3 block is under previous; smoke-v1 has no e5 rows and keeps its e3 entry.
- The v20 rows (runs/eval/fr-keepout@v20-e5) were not opened, published or compared (pcb-wfb).
