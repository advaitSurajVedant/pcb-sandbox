---
name: plan-diagnose-class-free-check-stage-counts-in-log
description: When a diagnose rules "free: router stopped early, give it time", rg the run's err.log stage lines first — the loss may be after a stage that had laid nearly everything (E173→E174)
metadata:
  type: feedback
---

E173 ruled 120-channel's plan-board misses "free (stops early) → give it the time left". One rg of the run's err.log
(runs/e143/e161/<board>/err.log: e136/e140/e161 lines) showed the planner laid 235 of 249 in 198 s and take-back left
24 open, yet the board ended at 47: the loss is AFTER the planner (Freerouting or clean-up), not a short clock.

**Why:** a time change is void if clean-up deletes the copper; the pre-rule alone would have spent a full job on it.
**How to apply:** before turning a "free" branch into a time experiment, read the per-stage counts in the log; make
step 1 of the new exp a stage count with a pre-ruled stop (clean-up deletes ≥ half, or the stage used all its time).
Related: [[plan-diagnose-class-check-layer-field-sharpens-fix]], [[plan-builder-stage-counter-misread-check-log-line]].
