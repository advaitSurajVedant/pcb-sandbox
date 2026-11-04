---
name: plan-control-arm-same-errors-procedure-fails
description: In a model-vs-random-vs-none finisher, equal new errors in all arms (incl. no-spot) means the shared rip/put-back fails, not the model; read N first
metadata:
  type: feedback
---
When a partial arm table shows the same new-error count in the model arm, the random arm and the no-model arm
(E339 11-04: pwm 2/2/2, karabas 40/40/40; karabas 1 via open -> 23-28 after a 2 mm window ripped 45 nets),
the failing part is the shared procedure (window rip, Freerouting re-route, put-back), not the model.
**Why:** a model can't be judged while the procedure under it breaks the board; running Aleste then would spend
hours measuring the procedure's damage.
**How to apply:** at PLAN, read the no-model arm first. If it adds errors, make the next step find the error source per
row and fix the put-back on the small boards. Gate the big-board launch on M beating R and N there. Also check
rows that closed with 0 errors but were not kept (exg R): the keep rule may be the bug.
Related: [[plan-untested-return-path-check-while-long-run]], [[plan-oracle-whole-plan-before-choice-search]].
