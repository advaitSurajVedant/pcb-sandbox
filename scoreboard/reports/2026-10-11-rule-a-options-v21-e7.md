# Options A and B of the promote-comparison request on fr-keepout@v21 under e7 (measurement, no verdict)

Task pcb-n1bx; request comms/rfc/2026-10-11-promote-comparison-flipping-boards.md. Measurement, no verdict: stored rows only, nothing routed, no DRC, no eval/ edit, no line in scoreboard/evaluated.txt, champions.json untouched, no hidden-test call. fr-keepout-v22's verdict stands as published. No word here on which option is better.

## Reading

- under released, condition 2 holds in 0 of 6 null lines (own bar 0 of 3, leave one out 0 of 3) on dev-v2. Failing: c1 own bar: clean share; c2 own bar: clean share; c3 own bar: clean share; c1 leave one out: clean share; c2 leave one out: clean share and T2; c3 leave one out: clean share.
- under A, condition 2 holds in 4 of 6 null lines (own bar 3 of 3, leave one out 1 of 3) on dev-v2. Failing: c1 leave one out: clean share; c2 leave one out: T2.
- under B, condition 2 holds in 4 of 6 null lines (own bar 3 of 3, leave one out 1 of 3) on dev-v2. Failing: c1 leave one out: clean share; c2 leave one out: T2.
- dev-v2, control WORSE-1: under released stopped by condition(s) 2,3,4, seen by 4, condition 2 failing halves: clean share; under A stopped by condition(s) 2,3,4, seen by 2,4, condition 2 failing halves: clean share; under B stopped by condition(s) 2,3,4, seen by 2,4, condition 2 failing halves: clean share.
- dev-v2, control WORSE-3: under released stopped by condition(s) 2,3,4, seen by 4, condition 2 failing halves: clean share; under A stopped by condition(s) 2,3,4, seen by 2,4, condition 2 failing halves: clean share; under B stopped by condition(s) 2,3,4, seen by 2,4, condition 2 failing halves: clean share.
- dev-v2, line 4 (fr-keepout-v22's rows, INFORMATIONAL, not a verdict): under released condition 2 fails on clean share, failing conditions 2, promote branch no; under A condition 2 holds, failing conditions none, promote branch yes; under B condition 2 holds, failing conditions none, promote branch yes.
- under released, condition 2 holds in 6 of 6 null lines (own bar 3 of 3, leave one out 3 of 3) on dev-v1.
- under A, condition 2 holds in 6 of 6 null lines (own bar 3 of 3, leave one out 3 of 3) on dev-v1.
- under B, condition 2 holds in 6 of 6 null lines (own bar 3 of 3, leave one out 3 of 3) on dev-v1.
- dev-v1, control WORSE-1: under released stopped by condition(s) 2,3,4, seen by 2,4, condition 2 failing halves: clean share; under A stopped by condition(s) 2,3,4, seen by 2,4, condition 2 failing halves: clean share; under B stopped by condition(s) 2,3,4, seen by 2,4, condition 2 failing halves: clean share.
- dev-v1, control WORSE-3: under released stopped by condition(s) 2,3,4, seen by 2,4, condition 2 failing halves: clean share; under A stopped by condition(s) 2,3,4, seen by 2,4, condition 2 failing halves: clean share; under B stopped by condition(s) 2,3,4, seen by 2,4, condition 2 failing halves: clean share.
- dev-v1, line 4 (fr-keepout-v22's rows, INFORMATIONAL, not a verdict): under released condition 2 holds, failing conditions 3, promote branch no; under A condition 2 holds, failing conditions 3, promote branch no; under B condition 2 holds, failing conditions 3, promote branch no.

## Table

Intervals: mean [lower, upper] of A - B over boards. Conditions: 1 integrity and no shorts, 2 not worse, 3 improves, 4 no regression, 5 same conditions. "Failing" lists the conditions that fail, for released / A / B. Option A's interval is over the steady boards only; option B tests the released interval against -m.

| suite | A against B | released decision | T2 | clean share, released | cond 2 released | A: left out | clean share, option A | cond 2 A | B: -m | cond 2 B | failing: released / A / B |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev-v2 | v22's rows (line 4, not a verdict) | inconclusive (failed 2_not_worse) | +0.0138 [+0.0024, +0.0281] | -0.0238 [-0.0536, +0.0000] | NO (clean share) | 3 | +0.0000 [+0.0000, +0.0000] | yes | -0.0631 | yes | 2 / none / none |
| dev-v2 | c1, own bar | inconclusive (failed 2_not_worse, 3_improves) | +0.0014 [-0.0005, +0.0041] | -0.0238 [-0.0536, +0.0000] | NO (clean share) | 3 | +0.0000 [+0.0000, +0.0000] | yes | -0.0631 | yes | 2,3 / 3 / 3 |
| dev-v2 | c2, own bar | inconclusive (failed 2_not_worse, 3_improves) | -0.0013 [-0.0041, +0.0009] | +0.0119 [-0.0119, +0.0417] | NO (clean share) | 3 | +0.0000 [+0.0000, +0.0000] | yes | -0.0631 | yes | 2,3 / 3 / 3 |
| dev-v2 | c3, own bar | inconclusive (failed 2_not_worse, 3_improves) | -0.0001 [-0.0022, +0.0017] | +0.0119 [-0.0119, +0.0417] | NO (clean share) | 3 | +0.0000 [+0.0000, +0.0000] | yes | -0.0631 | yes | 2,3 / 3 / 3 |
| dev-v2 | c1, leave one out | reject (failed 4_no_regression) | +0.0021 [-0.0008, +0.0062] | -0.0357 [-0.0804, +0.0000] | NO (clean share) | 2 | -0.0185 [-0.0556, +0.0000] | NO (clean share) | -0.0631 | NO (clean share) | 2,3,4 / 2,3,4 / 2,3,4 |
| dev-v2 | c2, leave one out | inconclusive (failed 2_not_worse, 3_improves) | -0.0020 [-0.0061, +0.0014] | +0.0179 [-0.0179, +0.0625] | NO (clean share, T2) | 2 | +0.0185 [+0.0000, +0.0556] | NO (T2) | -0.0631 | NO (T2) | 2,3 / 2,3 / 2,3 |
| dev-v2 | c3, leave one out | inconclusive (failed 2_not_worse, 3_improves) | -0.0001 [-0.0032, +0.0026] | +0.0179 [-0.0179, +0.0625] | NO (clean share) | 2 | +0.0185 [+0.0000, +0.0556] | yes | -0.0631 | yes | 2,3 / 3 / 3 |
| dev-v1 | v22's rows (line 4, not a verdict) | inconclusive (failed 3_improves) | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 0 | +0.0000 [+0.0000, +0.0000] | yes | -0.0050 | yes | 3 / 3 / 3 |
| dev-v1 | c1, own bar | inconclusive (failed 3_improves) | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 0 | +0.0000 [+0.0000, +0.0000] | yes | -0.0050 | yes | 3 / 3 / 3 |
| dev-v1 | c2, own bar | inconclusive (failed 3_improves) | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 0 | +0.0000 [+0.0000, +0.0000] | yes | -0.0050 | yes | 3 / 3 / 3 |
| dev-v1 | c3, own bar | inconclusive (failed 3_improves) | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 0 | +0.0000 [+0.0000, +0.0000] | yes | -0.0050 | yes | 3 / 3 / 3 |
| dev-v1 | c1, leave one out | inconclusive (gate holds on guard; promotion needs the dev suite) | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 0 | +0.0000 [+0.0000, +0.0000] | yes | -0.0050 | yes | none / none / none |
| dev-v1 | c2, leave one out | inconclusive (failed 3_improves) | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 0 | +0.0000 [+0.0000, +0.0000] | yes | -0.0050 | yes | 3 / 3 / 3 |
| dev-v1 | c3, leave one out | inconclusive (failed 3_improves) | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 0 | +0.0000 [+0.0000, +0.0000] | yes | -0.0050 | yes | 3 / 3 / 3 |
| dev-v2 | WORSE-1 (c1 made worse, own bar) | reject (failed 4_no_regression) | +0.0014 [-0.0005, +0.0041] | -0.0417 [-0.0893, -0.0060] | NO (clean share) | 3 | -0.0189 [-0.0566, +0.0000] | NO (clean share) | -0.0631 | NO (clean share) | 2,3,4 / 2,3,4 / 2,3,4 |
| dev-v2 | WORSE-3 (c1 made worse, own bar) | reject (failed 4_no_regression) | +0.0014 [-0.0005, +0.0041] | -0.0774 [-0.1488, -0.0238] | NO (clean share) | 3 | -0.0566 [-0.1321, +0.0000] | NO (clean share) | -0.0631 | NO (clean share) | 2,3,4 / 2,3,4 / 2,3,4 |
| dev-v1 | WORSE-1 (c1 made worse, own bar) | reject (failed 4_no_regression) | +0.0000 [+0.0000, +0.0000] | -0.0103 [-0.0309, +0.0000] | NO (clean share) | 0 | -0.0103 [-0.0309, +0.0000] | NO (clean share) | -0.0050 | NO (clean share) | 2,3,4 / 2,3,4 / 2,3,4 |
| dev-v1 | WORSE-3 (c1 made worse, own bar) | reject (failed 4_no_regression) | +0.0000 [+0.0000, +0.0000] | -0.0309 [-0.0722, +0.0000] | NO (clean share) | 0 | -0.0309 [-0.0722, +0.0000] | NO (clean share) | -0.0050 | NO (clean share) | 2,3,4 / 2,3,4 / 2,3,4 |

## Option A: boards left out and steady boards below B

- dev-v2, v22's rows (line 4, not a verdict): left out 3 (cat-trainer_teensy_base_pcb, deskbot_breakout, hm-mod-rpi-rtc_hm-mod-rpi-rtc); 53 steady boards; A below B on steady boards: none.
- dev-v2, c1, own bar: left out 3 (cat-trainer_teensy_base_pcb, deskbot_breakout, hm-mod-rpi-rtc_hm-mod-rpi-rtc); 53 steady boards; A below B on steady boards: none.
- dev-v2, c2, own bar: left out 3 (cat-trainer_teensy_base_pcb, deskbot_breakout, hm-mod-rpi-rtc_hm-mod-rpi-rtc); 53 steady boards; A below B on steady boards: none.
- dev-v2, c3, own bar: left out 3 (cat-trainer_teensy_base_pcb, deskbot_breakout, hm-mod-rpi-rtc_hm-mod-rpi-rtc); 53 steady boards; A below B on steady boards: none.
- dev-v2, c1, leave one out: left out 2 (deskbot_breakout, hm-mod-rpi-rtc_hm-mod-rpi-rtc); 54 steady boards; A below B on steady boards: cat-trainer_teensy_base_pcb.
- dev-v2, c2, leave one out: left out 2 (cat-trainer_teensy_base_pcb, deskbot_breakout); 54 steady boards; A below B on steady boards: none.
- dev-v2, c3, leave one out: left out 2 (cat-trainer_teensy_base_pcb, hm-mod-rpi-rtc_hm-mod-rpi-rtc); 54 steady boards; A below B on steady boards: none.
- dev-v2, WORSE-1 (c1 made worse, own bar): left out 3 (cat-trainer_teensy_base_pcb, deskbot_breakout, hm-mod-rpi-rtc_hm-mod-rpi-rtc); 53 steady boards; A below B on steady boards: AmpOne_dev-AmpOne.
- dev-v2, WORSE-3 (c1 made worse, own bar): left out 3 (cat-trainer_teensy_base_pcb, deskbot_breakout, hm-mod-rpi-rtc_hm-mod-rpi-rtc); 53 steady boards; A below B on steady boards: AmpOne_dev-AmpOne, Neptune-Hardware_DataAcquisitionBoard, PCB_serie_led_strip.
- dev-v1, WORSE-1 (c1 made worse, own bar): left out 0 (); 97 steady boards; A below B on steady boards: lumenpnp__blade-ph-idc-adapter__33b689.
- dev-v1, WORSE-3 (c1 made worse, own bar): left out 0 (); 97 steady boards; A below B on steady boards: lumenpnp__blade-ph-idc-adapter__33b689, lumenpnp__pi-interface__548176, lumenpnp__xy-limit__804daf.

## Option B: the margin m

- dev-v2, B = v21's bar: 3 rows a board, sum of the boards' variances 1.0000, se 0.02525, 2.5 x se 0.06313, m 0.06313 = 3.54 boards.
- dev-v2, B = own bar: 3 rows a board, sum of the boards' variances 1.0000, se 0.02525, 2.5 x se 0.06313, m 0.06313 = 3.54 boards.
- dev-v2, B = leave one out (c1 left out): 2 rows a board, sum of the boards' variances 1.0000, se 0.02525, 2.5 x se 0.06313, m 0.06313 = 3.54 boards.
- dev-v2, B = leave one out (c2 left out): 2 rows a board, sum of the boards' variances 1.0000, se 0.02525, 2.5 x se 0.06313, m 0.06313 = 3.54 boards.
- dev-v2, B = leave one out (c3 left out): 2 rows a board, sum of the boards' variances 1.0000, se 0.02525, 2.5 x se 0.06313, m 0.06313 = 3.54 boards.
- dev-v1, B = v21's bar: 3 rows a board, sum of the boards' variances 0.0000, se 0.00000, 2.5 x se 0.00000, m 0.00500 = 0.48 boards.
- dev-v1, B = own bar: 3 rows a board, sum of the boards' variances 0.0000, se 0.00000, 2.5 x se 0.00000, m 0.00500 = 0.48 boards.
- dev-v1, B = leave one out (c1 left out): 2 rows a board, sum of the boards' variances 0.0000, se 0.00000, 2.5 x se 0.00000, m 0.00500 = 0.48 boards.
- dev-v1, B = leave one out (c2 left out): 2 rows a board, sum of the boards' variances 0.0000, se 0.00000, 2.5 x se 0.00000, m 0.00500 = 0.48 boards.
- dev-v1, B = leave one out (c3 left out): 2 rows a board, sum of the boards' variances 0.0000, se 0.00000, 2.5 x se 0.00000, m 0.00500 = 0.48 boards.

## Controls: the boards set to not clean

- dev-v2 WORSE-1: AmpOne_dev-AmpOne; released decision reject (failed 4_no_regression); boards the released condition 4 names: 1.
- dev-v2 WORSE-3: AmpOne_dev-AmpOne, Neptune-Hardware_DataAcquisitionBoard, PCB_serie_led_strip; released decision reject (failed 4_no_regression); boards the released condition 4 names: 3.
- dev-v1 WORSE-1: lumenpnp__blade-ph-idc-adapter__33b689; released decision reject (failed 4_no_regression); boards the released condition 4 names: 1.
- dev-v1 WORSE-3: lumenpnp__blade-ph-idc-adapter__33b689, lumenpnp__pi-interface__548176, lumenpnp__xy-limit__804daf; released decision reject (failed 4_no_regression); boards the released condition 4 names: 3.

## Control (before any option line)

- The released column reproduces scoreboard/reports/2026-10-11-rule-a-null-v21-e7.json (sha256 865918504487) on dev-v2, dev-v1: each null line's clean-share and T2 mean, lower and upper end to 4 decimals, the condition-2 flag, its failing halves and the decision; and v22's line equals its published rule A result (decision, reason, won / lost / tied, five conditions, three intervals to 6 decimals).

## Not checked

- Nothing was routed and no DRC ran: every number comes from stored rows of the 3 composed e7 runs.
- Seed 0 only; 3 champion runs, so option B's se rests on 3 runs (2 with one left out) and each count is out of 6 with no interval of its own.
- The controls change only clean_pass in A's row: a version that also loses T2 on a board is not modelled.
- The controls start from run c1, which is clean on none of the 3 flipping dev-v2 boards, so against the own bar its clean share starts at -.0238 and each control adds to that. A control that starts level with the bar on those boards was not in the task and was not run; what option B's clean-share half reads there is not measured (condition 4 does not depend on the option).
- With one run left out the bar has 2 runs, and option A's steady set is derived from those 2: a board that flips over 3 runs can be steady over 2 (c1 with one left out: cat-trainer_teensy_base_pcb).
- Option A and option B are this task's formulas (O4, O5 below); a release could write them differently.
- Whether rule A should change, and which option is better: not asked here and not answered.

## How it was computed

- Tool: scoreboard/tools/rule_a_options_v21_e7.py (steps rules, run, note). eval.compare from the main tree: eval/VERSION = e7, eval/ clean, only eval/RELEASES differs from the release commit fdd5eef.
- Settings as released: N_BOOT 10000, SEED 0, CONF 0.95, GATE_EPS 0.005, T2_TOL 0.005.
- The reading below was hashed at 2026-10-11T17:03:44-07:00 (sha256 fcf4de8c4ee5), before the first option line was computed.
- Row files and their sha256: the json beside this file, under sources.

## Reading (fixed and hashed before any option line was computed)
O1. Sides, as N1 of the null report (scoreboard/reports/2026-10-11-rule-a-null-v21-e7.md): B = rows of v21's
    composed e7 runs named in scoreboard/champions.json (sha256 checked). Null lines: A = run ck alone, k = 1, 2,
    3, against the own bar (B = all 3 runs) and with one left out (B = the other two), on dev-v2 and on dev-v1:
    6 lines a suite.
O2. Released column: eval.compare.decide as released under e7, through verdict_rerun.rule_a, settings and seed
    untouched. Its two halves of condition 2: the clean share holds when the lower end of the clean-share interval
    is >= -GATE_EPS; T2 holds when the lower end of the T2 interval is >= -GATE_EPS.
O3. Control first. Before any option line is computed the released column must equal the null report's json on
    each of its lines: clean-share and T2 mean, lower and upper end to 4 decimals, the condition-2 flag, its
    failing halves and the decision; and v22's line must equal its published rule A result (as N3 of the null
    report). A difference on dev-v2: stop, NOT MEASURED, with the differing line. A difference on dev-v1 only
    removes dev-v1's lines.
O4. Option A. A board is "steady" when its clean flag (eval/compare.py line 49) is the same in every one of B's
    rows, that is when its B clean value is exactly 0 or exactly 1. B's rows are the rows of that line's B side (3
    runs for the own bar, 2 with one left out), so the steady set is derived per line. The clean-share interval
    of option A = eval.compare.bootstrap (N_BOOT, SEED, CONF as released) of A's clean value minus B's clean
    value over the steady boards only, in board-name order. Clean-share half under A: its lower end >= -GATE_EPS
    (no steady board: fails). The T2 half and conditions 1, 3, 4 and 5 are the released ones, computed on every
    board (condition 3 still reads the released all-board intervals).
O5. Option B. Every board and the released clean-share interval. m = max(GATE_EPS, 2.5 x se) with
    se = sqrt(2 x the sum over boards of s_b^2) / n, where s_b^2 is the sample variance (divisor R - 1) of board
    b's clean flag over B's R rows and n the number of boards: the noise files' estimator (scoreboard/noise,
    se_formula) with the clean flag in place of T2. Fewer than 2 rows a board in B, or boards with different row
    counts: m = GATE_EPS. Clean-share half under B: the released lower end >= -m. Everything else as released.
O6. Condition 2 under an option = that option's clean-share half and the released T2 half. "All five hold" =
    conditions 1, 3, 4 and 5 as decide() returned them and that option's condition 2. "Promote branch" = all five
    hold on a suite whose role is dev (eval/compare.py lines 180-181). No other decision word is derived for an
    option.
O7. Controls, on dev-v2 and on dev-v1. WORSE-1 = a copy of run c1's rows in which the first board by name (sorted
    board key) among the boards clean in all 3 runs has clean_pass set to false in A's row; nothing else in the
    row changes (T2 and T3 stay, so only clean-share tests and condition 4 can see it); B = the own bar. WORSE-3 =
    the same with the first three such boards. Per option: "stopped by" = the conditions that fail on the control
    line; "seen by" = those of them that hold on c1's own-bar line under the same option; the failing halves of
    condition 2 are named beside them.
O8. Line 4: fr-keepout-v22's rows as its verdict built them (N1 of the null report) against v21's bar under each
    option, labelled "not a verdict". The published verdict (pcb-fq8p) stands whatever this line reads.
O9. The reading, in these words and no others: per option and suite "condition 2 holds in n of 6 null lines (own
    bar x of 3, leave one out y of 3)", each failing line with its failing half or halves; per control and option
    the stopped-by and seen-by lists; line 4 with its label. Facts only: no word on which option is better and
    none on whether rule A should change.

