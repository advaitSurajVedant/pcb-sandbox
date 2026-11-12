---
name: plan-dryfit-becomes-arm-in-pending-job
description: Core slot empty while a ceiling job waits → open a no-job dry-fit whose output joins the pending job as arms, with the ceiling stop pre-registered (E518, 11-12)
metadata:
  type: project
---
11-12: E517 ceiling job (designer copper v plain on P8000) was pending; core slot empty. Opened E518 (budget 2): s1 no-job dry fit of our own width-aware lay, s2 = own-fixed + own-movable arms added to the same ceiling job (pcb-fc3pp deps on the dry-fit bead). Stop rule written at creation: E518 stops if CEILING fails, whatever s1 says.

**Why:** jobs take ~10 h; adding arms to a pending job costs nothing, while a separate job later costs a day. Fixed/movable split separates "shape is wrong" from "FR can't adopt fixed own copper" (E216/E274).
**How to apply:** the own rule must not trace the designer's path (designer = control row only), else the arm duplicates designer-fixed. Also: E513's job finished ~9 h before its deferred read ETA again — check `gpu-run --status <id>` head line every PLAN ([[plan-deferred-read-check-job-done-early]]).
