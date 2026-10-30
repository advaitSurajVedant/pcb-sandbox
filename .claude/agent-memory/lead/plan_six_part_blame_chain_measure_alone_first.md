---
name: plan-six-part-blame-chain-measure-alone-first
description: Core line on P8000 PA region blamed a new part each exp (E236-E241: wire layer, path, lane geometry, pin zone, leg-lane join) without ever laying our own spines ALONE; next exp part A = ALONE vs SEQUENCE before any new code
metadata:
  type: project
---
Six core experiments (E236-E241) on P8000's PA region (44 connections) each named a different failing part; our own
spines were never laid one bus at a time (ALONE), only in SEQUENCE (11-15 of 44; designer paths 39, alone 44).
E241 DE (designer legs + our spine) 15: stub from leg end (~0.5 pitch) to our lane start (0.457) rejected.

**Why:** a blame chain that moves each experiment may be buses blocking each other, which a per-bus fix never sees.
**How to apply:** E243 part A = ALONE vs SEQUENCE for S and DE with a stop rule (DE ALONE >= 35 -> buses block each
other -> joint planning next, not matched lanes). In any core region test, measure ALONE before blaming geometry.
Related: [[plan-pin-zone-fails-split-leg-vs-spine]], [[plan-designer-arm-passes-own-plan-fails-new-planner-exp]].
