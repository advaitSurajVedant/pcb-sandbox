---
name: plan-diagnose-names-small-fix-fold-into-main-bet-dry-at-stage
description: Diagnose lands on a small fix inside the main bet's own part (E151 rule a, planner clearance 5-43 um short) → stop it, fold the fix into the main bet's next task with a dry that re-measures the same count at the same stage
metadata:
  type: feedback
---
When a 1-step diagnose lands on a pre-ruled class whose fix is small and sits in the main bet's own code (E151: the
via-free planner's wires at import broke 0.2 mm clearance 454/475 times, median 5 um, max 43 um), stop the diagnose
with the numbers and fold the fix into the main bet's next open task (pcb-jiyj) rather than opening a new experiment.
"2/1 OVER BUDGET" was the builder's start note + result note: one step, just stop it.

**Why:** cap was full (E108 scoring, E148, E149) and the main bet's next run needs legal copper or its gain is gone by
rule; a new exp would need a slot and an extra launch.

**How to apply:** the folded fix gets a margin above the worst measured shortfall (0.05 mm > 43 um), an env knob, and a
dry that re-measures the diagnosed count at the stage it occurred (import snapshot, no Freerouting) with a bar
(≤10 of 454) and a stop-and-report clause if it misses. Note side findings (legalize blind to those errors) for the
next related fix exp, not this task. See [[plan-pick-key-ranks-opens-before-drc-illegal-win]].
