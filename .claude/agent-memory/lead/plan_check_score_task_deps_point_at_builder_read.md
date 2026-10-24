---
name: plan-check-score-task-deps-point-at-builder-read
description: PLAN with a pre-created Referee "score if registered" task and an owner-approved long re-measure → bd show both; score task must be blocked-by the builder read, re-measure blocked-by that read too
metadata:
  type: feedback
---
Found 10-24 (E074): pcb-76b4 "[E074] score if registered" DEPENDED ON pcb-d90n (hours-long placement re-measure), not on the builder read pcb-lvyc. Had E074 registered, its screen would have waited behind the re-measure in the Referee's one job slot.

**Why:** pre-created score tasks get their --deps wrong easily (bd --deps direction, or the wrong id); nobody re-reads the DEPENDS ON block once created.

**How to apply:** each PLAN where a builder read may register and a long Referee job waits for the slot: `bd show <score task>` DEPENDS ON must name the builder read; make the long job also blocked-by that read (fix with `bd dep remove A B` / `bd dep add A B` = A depends on B) and append a note "registered -> screen first". Related: [[plan-referee-task-blocked-by-registering-task]], [[plan-owner-yes-remeasure-chain-after-main-bet-job]].
