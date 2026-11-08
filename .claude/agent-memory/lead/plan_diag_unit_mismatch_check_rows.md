---
name: plan-diag-unit-mismatch-check-rows
description: Diagnose check stated per decision but builder reported per bend (E451 33/57 bends vs >=20 of 29 decisions) — map rows before calling it decided
metadata:
  type: feedback
---
When a diagnose's check counts one unit (E451: decisions, >=20 of 29) and the builder reports another (33 of 57 bends),
map the rows to the check's unit before stopping it (E451: 20 of 24 bend nets had designer copper; no decision id logged).
**Why:** a pass in bends can hide decisions the designer never threads; the follow-up's target must use the threaded ones.
**How to apply:** in the next spec, ask the builder to log the decision id per row; put "or >= half of threaded" in the gate (E453).
