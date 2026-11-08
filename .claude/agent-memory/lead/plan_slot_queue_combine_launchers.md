---
name: plan-slot-queue-combine-launchers
description: When both gpu-run slots are held for hours (scoring + one exp job), spec a no-job step that writes one launcher running several exps' arms in one slot (E429+E413, 11-07)
metadata:
  type: project
---
Scoring holds one slot near-permanently (v64 7h+, then v65/v66/v67) and one exp job holds the other, so launches serialize for hours; E429 alone needed 3 jobs (r1-r3 one per tag).
**Why:** box has 32 cores; disjoint-board arms fit side by side if total board processes stay ≤ ~30.
**How to apply:** bill the write step to one exp (extend its budget once), make the launch bead depend on it, the other exp's read bead depend on the launch. Extend any exp whose launch+read would land past budget at PLAN (E413 3→4). Related: [[plan-split-write-launch-create-launch-bead-too]].
