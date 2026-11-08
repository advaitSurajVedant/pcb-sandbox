---
name: plan-diag-done-carry-directive-new-exp
description: When a directive's diagnose finishes (E449 for D016), stop it at PLAN and open the follow-up exp the same PLAN, step 1 a no-job count at the named spots
metadata:
  type: feedback
---
E449's rows said block-first loses by crossing nets that can't change layer (37 of 60 via, 268 vs 400 vias), not by stage-1 wires blocking (26%). Stopped E449 at PLAN and opened E450 (one-layer stage 1) for D016 in the same PLAN, with step 1 a no-job count of stage-1 wires at the 37 via spots and a stop rule (< half -> stop).
**Why:** a directive must never sit without a carrier; a cheap verify step before the version avoids a version with no target.
**How to apply:** exp new went through at 5 open (4 scoring), so scoring exps don't block a new one. Give the main bet the builder step when the side line ran last.
