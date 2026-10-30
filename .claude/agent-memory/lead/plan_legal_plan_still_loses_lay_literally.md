---
name: plan-legal-plan-still-loses-lay-literally
description: E246 made the bus plan legal (152 leg-spine clashes to 0) but sequence laying stayed 15/44 vs 32 alone; blame moved plan -> laying search; next = write plan geometry literally as copper (E247)
metadata:
  type: project
---
When a fix makes the plan legal and the sequence count does not move (E246 DE seq 15, alone 32, NO-GO), the laying step
is the part that fails: guided.py lay_bundle rebuilds lanes by offsetting a centreline (R.build_poly + lateral) and
searches on failure, so its copper need not match the geometry the legality check measured. Vias were never in the check.

**Why:** the core's blame moved 9 experiments on P8000 PA (E236-E246); each changed the plan but laid with the same search.
**How to apply:** spec the test that removes the suspect step entirely (E247: PCB_E247_LITERAL writes plan.json lanes
+ legs + via rows as copper, no search), plus a part A that measures laid-vs-planned distance and the first blocker of each
lost connection. If literal also loses (DE <= 20), the clash table names what the plan check lacks (vias, pads, locked
copper). Related: [[plan-six-part-blame-chain-measure-alone-first]], [[plan-keepouts-worse-plan-not-legal]].
