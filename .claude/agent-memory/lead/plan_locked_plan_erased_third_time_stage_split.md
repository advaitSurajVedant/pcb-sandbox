---
name: plan-locked-plan-erased-third-time-stage-split
description: E478 s3 locked bus (124 type-fix in FR input) ended 7/100 wires, 0/24 vias, legalize shorts 170 vs 36; third erasure (E465, E477, E478) → split import-clash vs collateral before any new shape
metadata:
  type: feedback
---
When a locked/fixed plan arm loses and survival is near zero (E478 s3: 7/100 wires, 0/24 vias; B legalize shorts 170 vs A 36; FR violations 361 vs 179), the failure is upstream of the shape: spend the last step on a stage table counted by plan coordinates (not by net) plus DRC on 01-import split into shorts touching plan copper (construction clash) vs elsewhere (legalize collateral). Bead says "do not propose a fix".
**Why:** third time planned copper vanished after Freerouting (E465 s7, E477, E478); each new bus shape stayed unmeasured.
**How to apply:** next core exp = "planned copper survives legalize" with same-job control before another shape. Stage snapshots' trace.jsonl has no per-net counts; log.txt has legalize shorts and trunks_merged. Related [[plan-gate-passed-at-stage-but-later-stage-erases]].
