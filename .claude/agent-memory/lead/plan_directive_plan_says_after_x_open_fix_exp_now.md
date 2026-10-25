---
name: plan-directive-plan-says-after-x-open-fix-exp-now
description: A directive's plan reading "the part to fix after <other exp>" is queuing it; with a free slot open its fix experiment the same PLAN, task p0
metadata:
  type: feedback
---
D003's plan said "the 21 moves that break spacing are the part to fix after E100" while only a diagnose carried it and a slot was free (2 of 3). That is queuing a directive behind other work. At 10-25 11:11 I opened E101 [finish] (budget 3) with the measured failure as target (31 of 31 "free" shifts rejected afterwards; karabas tried 0 in 477 s) and its step-1 task at p0.

**Why:** the brief says a directive's first step runs this cycle or the next; a snoozed p0 read (69fh) waking next cycle would push a p1 task two cycles out.

**How to apply:** each PLAN, scan every active directive's plan text for "after", "then", "once" and check its linked exps are not only a diagnose. Slot free -> new exp now; set its first task p0 when another p0 wakes next cycle. Read the measuring script's outcome labels first: E100's "shift_free_drc_rejected" covers both "DRC got worse" and "opens did not drop", so step 1 must split them. Related: [[plan-directive-carrier-stopped-next-part-runs-next-cycle]].
