---
name: plan-registered-version-dry-died-lead-makes-score-task
description: Builder registered a version but its in-step background big-board dry died with the step and it never made the Referee score task → lead creates the score task itself, tells builder to skip the dry
metadata:
  type: feedback
---
When the builder registers a version (brief: "FOR THE REFEREE") but its task stays in_progress because an in-step
background dry run died at the step's end (run.log only KiCad start-up lines, no process left), the lead creates the
"[E<n>] score <version>" Referee task itself (bars copied from `lab.py exp show` check, plus "a traceback = lost board,
report don't fix") and appends to the builder task: skip the dry, ONE exp step, close, then the next task.

**Why:** E121 (cycle 20261025-220902): bus-vias-v1 registered, 120-channel 900 s dry killed with the step; rerunning
it would cost a whole builder step while the Referee sat idle (its other task waits on the owner). The Referee's
screen runs that board anyway.

**How to apply:** check `pgrep` + the dry's run.log before deciding; if the wrapper already ran clean on one small
board, go straight to the screen. Related: [[plan-referee-slot-booked-use-builder-slot-launch-task]].
