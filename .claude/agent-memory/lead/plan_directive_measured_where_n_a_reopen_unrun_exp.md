---
name: plan-directive-measured-where-n-a-reopen-unrun-exp
description: When a directive's measure-only item reads 0 vs 0 because the test setting can't show it (D003 bundle vs one-wire in E123 windows, 41/53 blockers fixed), reopen a past exp that was stopped unrun for slot reasons, add the directive's control arm
metadata:
  type: feedback
---
A directive's measure-only item that reads 0 vs 0 is not evidence when the setting can't show the effect (E123: bundle
shift 0 vs one-wire 0, but 41 of 53 blockers were fixed copper). Don't close or leave the directive on a diagnose that
ends; find where the idea applies (autopsy cause "wires": PSLab/karabas/P8000, 62 opens) and an exp stopped UNRUN for a
slot (E117, 0 of 2 steps) — reopen it with --why-new "never ran" plus the directive's control arm (one-wire), as E124.

**Why:** exp similar scores the reopened idea 0.76 vs E117; lab.py accepts it with why-new; D003 got a real count.
**How to apply:** free 3rd slot + a directive carried only by a diagnose → check `exp similar` lessons for "Not run (0 of N)".
Related: [[plan-cap-full-main-bet-needs-slot-fold-directive]].
