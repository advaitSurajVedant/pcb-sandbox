---
name: plan-turn-cap-resume-cut-scope-rule-gap-band
description: Builder step hit the turn cap mid-gate (E137 pcb-2mqx, 1 of 3 boards run) → resume the same task with scope cut to the gate, move the next part to its own blocked task, pre-rule the gap band
metadata:
  type: feedback
---
When a builder step hits the 72-turn cap with a gate half-measured (E137 2mqx: PSLab 7/12 put back, karabas and P8000 not run),
don't open a new task for the rest: append notes to the in-progress task cutting scope to the gate only, move the
"next part" asked in the same task (step-2 harness dry run) into its own task blocked by it (bd dep add <new> <old>),
and pre-rule any band the check left open (50-80% put-back: one named fix in the step, decide on its re-run).
Also pre-create the Referee's "[E<n>] score ... if registered" task blocked by the deciding read.

**Why:** the ops report blamed scope (new engine + 3 boards + next harness in "1 step"); an open band (PSLab 58%) would
have left the builder with no call to make.

**How to apply:** at the PLAN after any turn_cap ops report; also read the job's out.log JSON yourself for a running
job's finished boards (E136 PSLab [0,20,10] vs v40 62) and append it to the read task. See [[planning-rules]].
