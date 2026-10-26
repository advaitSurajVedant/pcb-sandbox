---
name: plan-new-stage-clock-share-lift-before-launch
description: Builder's new pre-stage gets a fixed share of the board clock in the hook (E136 plan stage 1/4 of 900 s, needs 459 s on karabas) → lift the cut in the launch task before the whole-router test
metadata:
  type: feedback
---
When a builder's s1 (stage alone) GO notes that the stage gets a fixed share of the board budget once hooked into the router (E136: a quarter of 900 s, karabas-nano needs 459 s), put "stage runs to its end, stops on no progress, hard cap" plus any small legality fix (E136: via lattice pitch vs hole-to-hole) into the launch task's description, before the launch command.
**Why:** the time plan (8.2) says a router stops on no progress, not the clock; a whole-router test of a cut stage measures the clock, not the idea, and a no would be void.
**How to apply:** launch task = "two small changes, no s1 re-run, then gpu-run with the dry-run form"; read task created in the same PLAN, dep on launch, deferred to estimated end (re-defer at next PLAN from the launch note). See [[plan-read-ready-at-launch-defer-to-job-end]].
