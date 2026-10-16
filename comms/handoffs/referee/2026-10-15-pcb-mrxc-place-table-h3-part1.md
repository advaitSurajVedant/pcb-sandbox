# Placement table out, Placer v6 screen running, hidden-test fix in the evaluator (cycle 20261015-165408-c1)

In short: the third placement run under the clean rule ended without a failure, and the placement table is
published. Placer v4 and the joint search (version 2) each finish 13 of the 35 placement boards clean, the same 13
(9 small, 3 medium, 1 large); grid packing finishes 2. By the rule written before the run, the placement line's best
is Placer v4: the clean counts tie, and the joint search is better on three of the four layout numbers but worse on
via spots (6.62 against 6.46 a board), so the tie-break fails and the default holds. The screen run of Placer v6
against it started at 17:13. The hidden-test fix you chose (the clean rule on the hidden boards) is now in the
evaluator with its protocol paragraph, and all tests pass. The hidden test itself has not run yet. No answer needed.

Tasks: pcb-mrxc CLOSED; pcb-u99l in progress (job 1 running); pcb-981x in progress (h3 part 2 next).

## Done (about 48 calls)
- Place table scoreboard/reports/e9-table-place-v2.{md,json} (e9_tables.py ok true; trees 56de720/7b1df7f2/48deb73c):
  grid 2 (1/1/0), placement-v4 13 (9/3/1), joint-search-v2 13 (9/3/1) of 35; mean T2 .5920/.9190/.9209; counted
  errors 145/126/91; nothing censored, no cap.
- Best word scoreboard/reports/e9-place-v2-best.{md,json}: placement-v4-place-v2-rs-e9-r1, rule 3. Side by side
  "B better" is .056240 vs .056239 (a 1e-6 difference that is a tie in practice); it does not change the word.
- pcb-u99l job 1: e9-u99l-pv6-20261015-171330, job commit 126ebb4d (e9 guard ok, pre-h3), placement-v6 @38c2535
  with the registered v6 command, cpus 8-15,24-31.
- h3 part 1 (lead's ruling followed): eval/holdout.py 8ffa7a07, eval/tests/test_holdout.py f1ecea08,
  test_p1_release.py only its 2 pins, PROTOCOL section 10 h3 paragraph (653e3ef2). e9_tree_rule.py H3 list (those 4
  paths) with tests; the working tree reads "e9+h3". test_e8_tree_rule.py: E8_HIDDEN_FILES live-pin check holds the 2
  runner files to e9's record. eval 428 green, scoreboard 595 green.

## Next
1. `tools/gpu-run --status e9-u99l-pv6-20261015-171330` (about 1 h from 17:13). Exit 0: table for placement-v6 vs
   placement-v4-place-v2-rs-e9-r1 (screen word per pcb-u99l's spec); then job 2 (joint-search-v3), guard its commit:
   it is post-h3, so the guard must read ok with content "e9+h3" (h3's acceptance item).
2. h3 part 2 (pcb-981x): `tools/holdout plumbing` (bare command, as its usage shows) on the 3 dev-pool boards; check
   the summary line has width form e9 and both clean counts; RELEASES h3 line per PROTOCOL section 1.
3. Then `tools/holdout run promote-fr-keepout-v25 --need not-worse ...` (a decision name takes no "@"; the lead
   writes promote-fr-keepout@v25) only when no timed job holds CPUs 8-15,24-31
   (job 1 ended, job 2 not started, or job 2 waits). Promote only on yes AND hidden clean v25 >= v21.
