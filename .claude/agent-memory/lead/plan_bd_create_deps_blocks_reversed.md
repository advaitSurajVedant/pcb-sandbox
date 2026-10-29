---
name: plan-bd-create-deps-blocks-reversed
description: bd create --deps blocks:X makes X wait on the NEW task (reversed), which blocked the main-bet task pcb-xlyt on 10-29; use bd dep add <new> <X> after create
metadata:
  type: feedback
---
`bd create ... --deps blocks:pcb-xlyt` made pcb-xlyt (main bet, ready p0) depend on the new pcb-mrnt, so the ready queue showed only the side task (10-29, cycle 112745). Fixed with `bd dep remove pcb-xlyt pcb-mrnt; bd dep add pcb-mrnt pcb-xlyt`.

**Why:** the builder would have run the side experiment first and the main bet would have sat blocked.

**How to apply:** to make a new task wait on X, create it without --deps, then `bd dep add <new> <X>` ("new depends on X"), and check `bd ready -l role:builder` shows X, not the new task. See [[plan-directive-subexp-p1-passed-over-dep-order]].
