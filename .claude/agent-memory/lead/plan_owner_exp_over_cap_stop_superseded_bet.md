---
name: plan-owner-exp-over-cap-stop-superseded-bet
description: Owner creates an experiment that pushes open count past 3 → stop the bet whose premise the owner's change removes, never the only carrier of a directive
metadata:
  type: feedback
---
When the owner pre-creates an experiment (8.2: D011/E099 + task pcb-fmhl + Referee pcb-d7l7) and the brief shows 4 of at most 3 open, stop the open bet whose reason the owner's change removes (E095 power-first worked around the 560 s limit the time plan lifts), even if it passed its builder test; keep any experiment that is a directive's only open carrier (E098 for D002/D003). Lesson says how to retry it (code default-off, "retest on E099's version if Aleste still runs out").

**Why:** stopping a directive's only carrier = parking it (forbidden); a superseded workaround costs least to drop.

**How to apply:** relink directives that listed the stopped exp (`directive read D<n> --exp A,B` comma list); close its tasks (score task blocked → `bd close --force`). Owner's multi-step task that can't launch long runs in-step: append notes splitting it (code+dry now, launch = STEP 0 of the next builder task, read task created by lead when the job ends) rather than rewriting it. Cycles run ~6 min apart, so long jobs span many cycles — don't block tasks on a job via deps. Related: [[plan-launch-step-pairs-with-other-experiment]].
