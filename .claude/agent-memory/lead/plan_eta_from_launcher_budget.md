---
name: plan-eta-from-launcher-budget
description: Job ETA must come from the launcher's per-board budget and arm layout, and the pre-written GO rule must match the boards the job actually runs (E453)
metadata:
  type: feedback
---
Estimate a job's end from the launcher (per-arm budget s, parallel vs sequential arms, --boards default), not from a guessed "~25 min/run". E453: karabas 3714 s per arm, parallel → ~66 min; I wrote "ends within minutes" twice and burned wait cycles. Also the pre-written GO rule named 120-channel and the check named Aleste, but the launcher default ran karabas only.

**Why:** wrong ETA made STATUS false and spent cycles on polls; a GO rule naming unrun boards gets argued after the read.
**How to apply:** at launch PLAN, read out.log RUN lines + launcher BOARDS/budget; write ETA = max arm budget + import/DRC; fix GO rule to the boards run (void the others in writing) before the read. Liveness: arms' fr-work/freerouting.log mtime, not gpu-run heartbeat. Tell builder a poll is not a lab step.
