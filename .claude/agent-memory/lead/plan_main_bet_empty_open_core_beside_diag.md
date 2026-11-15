---
name: plan-main-bet-empty-open-core-beside-diag
description: When only a diagnose exp is open and its job will idle the builder, open the core exp whose step 1 is offline beside the job, with a stop branch tied to the diag result (E547/E548, 11-15)
metadata:
  type: feedback
---
Main bet slot empty, diagnose E547 (designer-copper oracle on karabas, 65 min job) about to launch, no beads open at all.
Opened E548 core: the blind rule the diag's CONFIRMED branch would need, step 1 offline (answer key = diag's net list, never an input), 2 CPUs outside the job's set, check pre-registers "STOP if E547 REFUTED".
**Why:** main bet must get every other builder step; waiting for the diag call leaves the builder idle and the slot empty for a cycle.
**How to apply:** pair an oracle diag with its blind-rule core step 1 offline; gate step 2 on both the diag call and step 1 GO. Also: full-set referee re-run bead chained after the job (dep on the read bead) so the cause map refreshes without overlapping jobs.
