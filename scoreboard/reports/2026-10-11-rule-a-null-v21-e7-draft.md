# Rule A on the champion itself: draft (pcb-7yts)

Written 2026-10-11T16:17:38-07:00, before any decide() call of this measurement.

## Reading (fixed before any decide() output of this measurement was read)
N1. Sides. Control: A = fr-keepout-v22's rows as its verdict built them (reading rule R8 of
    scoreboard/reports/2026-10-11-fr-keepout-v22-e7.md: the first rows of each suite, plus on dev-v2 the second
    rows the published report names), B = the rows of v21's 3 composed e7 runs named in scoreboard/champions.json.
    Own bar, k = 1, 2, 3: A = the rows of run ck alone (one row a board), B = the rows of all 3 runs, built by the
    same call as for v22 (so A's rows are among B's). Leave one out: A = run ck, B = the rows of the other two.
    Every file's sha256 is checked (the champion's against champions.json, v22's against its published report).
N2. The call is eval.compare.decide as released under e7, through the verdict's own wrapper
    (verdict_rerun.rule_a), role from A's run meta (dev-v2 "dev", dev-v1 "guard"), the module's bootstrap
    settings and seed untouched (N_BOOT, SEED, CONF, GATE_EPS as the release has them).
N3. Control. On dev-v2 the decision, the reason, won / lost / tied, the five conditions and the three intervals
    (6 decimals) must equal the published ones, and the bead's words (inconclusive, failed 2_not_worse, clean
    share -.0536 to 0, 13 / 5 / 38). If not: stop, NOT MEASURED, with the difference. The same comparison on
    dev-v1; a difference there only removes dev-v1's lines (reported as not measured).
N4. "Condition 2 fails" = decide() returns conditions["2_not_worse"] false. Its parts, as PROTOCOL.md section 6
    item 2 and eval/compare.py write them: the clean share fails when the lower end of its interval is below
    -GATE_EPS, T2 fails when the lower end of its interval is below -GATE_EPS. T3 is no part of condition 2 in
    the release; its interval is printed as information only.
N5. The reading, in these words and no others: "condition 2 fails for the champion's own run in n of 3 (own bar)
    and m of 3 (leave one out) on dev-v2", for each failing run which part fails, then the same two counts for
    dev-v1. Condition 3 ("improves") is expected to fail for a run against itself and is not the question; the
    table shows it. No proposal to change the rule; v22's verdict is not read again and stands as published.
N6. Table columns: decision, each condition yes / NO, the clean-share mean and interval, the T2 mean and
    interval, won / lost / tied, A's clean count (the sum of A's clean values over the boards), and the boards
    where A's clean value is below B's. v22's published line stands beside them.
N7. A defect seen in decide() goes under "For the lead" as a fact with file and line, nothing more.
