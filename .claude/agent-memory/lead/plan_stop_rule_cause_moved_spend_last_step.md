---
name: plan-stop-rule-cause-moved-spend-last-step
description: When a builder's STOP is against a rule built on a wrong cause (E465 s8 clashes vs dangling ends), spend the last budgeted step on the real cause instead of stopping
metadata:
  type: feedback
---
A pre-set stop rule ("locked legalize keeps >=611 else stop E465") assumed removals were clashes; s8 showed all 50 were
track_dangling cascades from 25 unjoined ribbon ends. The experiment's own check was never measured, so that is
"unmeasured", not negative; the last budgeted step (7/7) went to joining the ends (pcb-52m99) rather than stopping.

**Why:** stopping the main bet with 3 others waiting a day each on the Referee leaves the builder idle for days, and the
real lever (end joins, reuse E394 snap) was one cheap no-job step away.
**How to apply:** before applying a stop rule, check its premise still matches the builder's measured cause; if not and
budget remains, spec the real cause with a tight GO/STOP; re-measure carried numbers (777 mm was not re-measured).
Related: [[plan-unmeasured-not-negative-extend-once]], [[plan-gate-passed-at-stage-but-later-stage-erases]].
