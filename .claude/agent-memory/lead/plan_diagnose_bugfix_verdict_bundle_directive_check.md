---
name: plan-diagnose-bugfix-verdict-bundle-directive-check
description: When a diagnose verdict says "bug fix" and a stopped directive test failed only because of that bug, open the fix as fr-wrapper (--bugfix) and put the rerun of that test inside it as a side measure
metadata:
  type: feedback
---
E081 (10-24) found 0.77 of legalize removals/errors were a rules mismatch (pad-local clearance, via annular after SES truncation, edge clearance). E077's bus arm had failed on exactly those via errors. I opened E082 as `--lever fr-wrapper --bugfix "..."` (lab.py refuses `--lever router`; valid: core, learn, finish, group, place, fr-wrapper, scorer, data, infra, diagnose) and folded the bus-arm rerun on the 3 boards into its check, instead of a 4th experiment.

**Why:** slots are capped at 3 (E076, E080 open); the owner's bus directives (D002/D003) needed a next step, and the rerun is a check of the same fix.

**How to apply:** after a diagnose verdict, re-link directives that pointed at the diagnose exp to the new open ids (`directive read --exp`); chain the waiting read task blocked-by the new p0 builder task when its job is still running. Related: [[plan-relink-directive-from-stopped-experiment]], [[plan-referee-task-blocked-by-registering-task]].
