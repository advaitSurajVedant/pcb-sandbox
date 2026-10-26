---
name: plan-count-double-logged-steps-before-extending
description: Before calling an experiment over budget (or extending it a second time), list its steps by cycle; builders often log one step twice in one cycle
metadata:
  type: feedback
---
Before deciding an experiment is at or over budget, list `lab.py exp show E<n>` steps[] by cycle. Two entries in one cycle = one builder step logged twice (start + done notes). Correct with `lab.py exp budget --add <doubles> --why "Correction of N double counts, not more work: ..."` naming the cycles; this is not the one allowed extension.

**Why:** E145 (10-26) read 6/6 with its read still pending and already extended once; listing steps showed cycles 090814 and 113622 each logged twice (real 4 of 6). E140 and E143 had the same pattern. Without the check I would have folded the read into another experiment's step or broken the "extend once" rule.

**How to apply:** at every PLAN where an exp's next step would exceed its budget, run the steps-by-cycle listing first. Also tell the read/launch spec to register a version in the same step when GO, so the Referee path needs no extra step. Related: [[plan-diagnose-arm-void-and-double-step-count]].
