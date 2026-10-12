# Options A and B on the champion's own runs: draft (pcb-n1bx)

Written 2026-10-11T17:03:44-07:00, before any option line of this measurement.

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
