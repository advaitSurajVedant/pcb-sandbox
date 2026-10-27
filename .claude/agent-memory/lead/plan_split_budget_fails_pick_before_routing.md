---
name: plan-split-budget-fails-pick-before-routing
description: Two routes inside one board budget failed twice (E148 side by side, E154 one after the other); next form picks the route before routing from a board fact (E155); builder may label a read with the old exp id
metadata:
  type: project
---
Running two routes in one board's e13 budget fails both ways: side by side (E148, over time) and sequential (E154, in time but Router v40 at ~half time: Aleste 184 vs 92, karabas 43 vs 19, PSLab 146 vs 63). Only 120-channel gained.

**Why:** Router v40/Freerouting is very time-sensitive on big boards; any split costs more than the plan gains.
**How to apply:** don't propose any arm that shares a board budget. Pick per board before routing (E155: one board fact, pre-ruled threshold; v40 boards need no new run). Also: the E154 read was written by scripts/e148_read.py to runs/builder/e148/s7.json and the builder's handoff called it "E148 read" without logging the step or stopping E154 — check the s<N>.json mtime and the job name, then stop the right exp yourself. PSLab plan DRC still disputed (s7 519 clearance vs E152 0 under board rules) — see [[plan-diagnose-ruling-a-measuring-error-fold-into-tasks]].
