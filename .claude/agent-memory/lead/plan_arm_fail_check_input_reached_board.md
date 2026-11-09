---
name: plan-arm-fail-check-input-reached-board
description: A trial arm "failed" but its planned copper never reached the board (E465 put-back gated on an env the plan-dir path never set) — check import-stage presence before writing a lesson
metadata:
  type: feedback
---
Before stopping a trial whose arm kept less than plain, check the arm's input copper is on the board at the first stage snapshot. E465: fixed ribbons 824 ribbon mm in the lay (696 sbs), 1.5 ribbon mm at 01-import (74 sbs), because `trunk_fix merge` ran only with E322_TRUNKS set and the E329_PLAN_DIR route never set it.

**Why:** the "FAIL" (121 mm, 54 opens) measured a wiring bug, not the idea; stopping would have recorded a false lesson.

**How to apply:** in the launch-step spec of any keep/fix arm, require a done-when line "planned mm on board at 01-import"; if a result fails, ask for that number first, then extend once (+2: fix+dry-run, launch) per [[plan-unmeasured-not-negative-extend-once]]. Don't carry "later stages remove nothing" from the broken run into the lesson.
