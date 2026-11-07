---
name: plan-clip-harness-seven-rounds-go-in-place
description: Clipped-window re-route failed 7 rounds (E387-E401, last 0/12 whole, score down on all 12) → re-route squares in place on the whole-board DSN after the pad snap (E402)
metadata:
  type: project
---
E401 s3 (11-06): own-net copper carried into the clip cut collisions to 3/17/1, but 0/12 squares whole, 2-10 of 13-33 lifted connections left open per square although each had a path before lifting, section score fell on all 12. Stopped at PLAN from the cut-off step's s3.json without spending a write-up step.
**Why:** each clip round fixed one edge cause and found another; the whole-board lift's old blocker (FR misread of wire ends, E139/E385) was fixed by the pad snap (E393/E394).
**How to apply:** don't open an 8th clip-edge fix; E402 gates whole-board identity start count (median of 3 <= 2) before lifting. Links [[plan-window-reroute-needs-clipped-board]].
