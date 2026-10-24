---
name: plan-opens-closed-is-not-clean-check-t3-rows
description: PLAN: a finisher closes a board's last opens on stored runs → read the Referee's T3_by_run for that board first; a counted DRC error keeps it unclean, so "opens 0" may not be a gain
metadata:
  type: feedback
---
E066 step 2 (10-24): the bundle-shift finisher closed Horticulture's 1 open in stored v40 runs 1 and 2, not run 3.
scoreboard/noise/e11-dev-v2-rs2.json showed Hort T3_by_run = [1, 1, 0]: runs 1 and 2 also carry a counted DRC error,
so the two "closed" runs may still be unclean; the only run with T3 0 was the one the finisher failed.
Clean = T0 true, T1 0, T2 1.0, T3 0 (eval/tests/test_compare.py:10). The builder's "DRC total" is kicad's raw count.
**Why:** planning a wire-and-register step on "opens closed" alone would spend a Referee screen on a board that cannot
turn clean.
**How to apply:** before deciding a finisher's go/stop, one python call on the noise file's board entry (T2/T3/
capped_error_types by run); spec the next step's PART 1 as a scorer re-score of the finished boards (playbook
score-board-pair-10, copy rule files next to routed.*). Gate on "scores clean", not "opens 0". A near-miss with a named
cheap fix got 1 last step past a spec's own stop line, stated openly in STATUS; see [[plan-learn-bet-fails-twice-switch-to-dense-target]].
