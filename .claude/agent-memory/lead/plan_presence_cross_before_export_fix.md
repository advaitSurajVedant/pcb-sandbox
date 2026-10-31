---
name: plan-presence-cross-before-export-fix
description: E295 s1 found 29/63 srambo lanes missing from Freerouting's input, but stage-08 open nets were missing 18/29 vs present 17/34 → presence barely saves a lane; cross before speccing the export fix
metadata:
  type: feedback
---

Before speccing a fix for "item X is missing from the next stage's input", cross the failure list with the
presence table: if present items fail about as often as missing ones, the missing-ness is not the main cause.

**Why:** E295 s1 (10-31): builder found 29 of 63 lanes dropped from board.dsn (length test, offset grows by rank).
One jq over runs/builder/e294/drc08.json (unconnected nets) against runs/builder/e295/a.md showed 18/29 missing
vs 17/34 present lanes still open: a fix-only step would have been judged on a cause worth ~12 points.

**How to apply:** at PLAN, one jq/rg cross (cheap, lead may do it); put the numbers in the bead and add a toy or
mechanism test (here: does Freerouting join at its own fixed wire's free end?) that can stop the idea before the run.
Related: [[plan-fr-ignores-fixed-copper-start-at-pad]], [[plan-check-what-counter-counts-before-dropping-step]].
