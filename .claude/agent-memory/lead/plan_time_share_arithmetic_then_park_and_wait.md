---
name: plan-time-share-arithmetic-then-park-and-wait
description: PLAN when a switch's read is void for "no time": do the stage-time arithmetic before speccing a time share; park if a 2nd route can't fit; WAITING FOR OWNER pauses only after the cycle
metadata:
  type: feedback
---
When a fast-loop read is void because a switch never ran ("no time"), first add up the stage times from the rows or
logs (placer, first route) against the board budget. If the switch needs a second full route that doesn't fit,
a "time share" small change would really be a time-split rework touching every board, so park the line instead
and offer the rework to the human as an option.

**Why:** c20261016-215539: js7-near5-on-r1 left 0 of 5 clean with open_moves "no time" on all 5; placer ~268 s +
first route 222-259 s left ~7 s of 600, a second route needs ~220 s; on boards where it had 120-190 s it cleaned 0 of 3.

**How to apply:** tools/pcb's owner_wait runs after a cycle ends, so the builder's close step (run card) in the same
cycle still runs; give it a tiny in_progress step. A conditional task blocked by that step needs `bd close --force`.
Rewrite the [human] question's default to "cycles stay paused" (the old default (b) no longer exists).
Related: [[review-last-line-parks-ask-human-with-default]], [[plan-gate-fail-rerun-built-switch-on-new-cluster]].
