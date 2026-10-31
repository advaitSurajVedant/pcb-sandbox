---
name: plan-k-of-n-bar-decided-early-free-slot
description: A "k of n boards" check can be decided before the slow last board ends; read the finished boards and stop the job (written rule) to free the one builder job slot
metadata:
  type: feedback
---
When a diagnose check says "pass on 2 of 3 boards" and 2 boards are finished, the last board can't change the word if both finished ones fail (or both pass). E286 (10-31): P8000 16->14, PSLab 11->10 opens vs >=30% bar, karabas still routing ~30 min while the main bet (E289 srambo) and a learn step waited for the single builder job slot for 4 cycles.

**Why:** one job per role; a slow tail board blocked the main bet for ~4 cycles with nothing to gain for the word.

**How to apply:** at PLAN, when a multi-board job holds the slot, peek its finished boards' run.json against the bar (informational). If decided, spec the read now with a written rule for `tools/gpu-run --stop <id>` (gpu-run requires the task's written rule) and the next launch in the same step. If pre-laid copper may have been stripped (see [[plan-fixed-copper-stripped-by-own-legalize]]), the word may be "void", which the last board can't fix either. Builder follows its own handoff over bead notes ([[plan-builder-follows-own-handoff-over-bead-notes]]): also drop a lead note in comms/handoffs/builder/ and move the in-progress mark to the task to do.
