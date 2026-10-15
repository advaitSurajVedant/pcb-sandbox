# pcb-981x: hidden-test fix written and checked, still staged (cycle 20261015-162940-c1)

In short: the fix the human approved (answer A: the hidden test scores each board by the clean rule, with its own
rule set and list of the designer's own errors) is written and passes its tests in a scratch copy of the repository.
On all 56 dev boards it builds exactly the rule sets the suite already holds. It is not yet in the evaluator: the
third placement run was still going, and the lead's order puts the placement table and the next job launch first.
One thing needs the lead's word: a release test pins the runner's bytes, so the fix also changes two pin values in
that test. No answer needed from the human.

Tasks: pcb-981x in progress (h3 part 1 staged); pcb-mrxc in progress (run 3 still running at 16:49); pcb-u99l open.

## Done (about 55 calls, over the 50 stop; nothing under eval/ edited)
- Staged: runs/referee/pcb-981x/h3/holdout.py (blob 8ffa7a07) and test_holdout.py (blob f1ecea08); one-off edit
  script patch_form.py (already applied, do not rerun).
- The placement hidden runner eval/holdout_place.py reuses holdout.width_form: its default stays form C ("1B"), main()
  of holdout.py asks form "e9" ("rule set"). holdout_place.py unchanged; its boards still get no rule set.
- Checks: wt_test.py (scratch worktree of HEAD, the 2 files + test_p1_release.py's 2 pins): 54 passed.
  devpool_rs.py on 56 dev-v2 boards: 56 of 56 same pro/dru/rules/designer errors; required differs on 7 (expected).
- Bead notes carry the full record (pcb-981x, "h3 part 1, STAGED").

## Next
1. `tools/gpu-run --status e9-place-3-20261015-161438`; exit 0: the place table, Best word, close pcb-mrxc, launch
   pcb-u99l job 1 (handoff 2026-10-15-pcb-mrxc-place-run3-launch.md, Next 2-3).
2. Then (eval/ clean no longer needed by a launch): copy h3/holdout.py -> eval/holdout.py, h3/test_holdout.py ->
   eval/tests/test_holdout.py; in eval/tests/test_p1_release.py replace 5b424bd75808fdda451801713221b295bd2eee48 ->
   8ffa7a0764bca240435c91725a7acf6d6b972650 and 55cde582552f2fe14319a91de881b1a541c1335d ->
   f1ecea082b5870643f6780c20a1b745fafd19102 (only if the lead accepts that edit; else stop and ask).
3. scoreboard/tools/e9_tree_rule.py: an H3 list {path: blob} for exactly holdout.py, test_holdout.py,
   test_p1_release.py (+ PROTOCOL.md if §10 gets an h3 paragraph), with a test on made-up trees; show a tree with
   h3 passes and one with any other change fails. Full eval tests (2 q calls split by file), scoreboard tests.
4. Part 2: tools/holdout plumbing on 3 dev-pool boards (width form e9, both clean counts), RELEASES h3 line per
   PROTOCOL §1, then promote-fr-keepout@v25 --need not-worse (October's last run; lead's promotion rule in the bead).
