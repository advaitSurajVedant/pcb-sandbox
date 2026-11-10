---
name: plan-main-bet-ended-diag-before-strategy
description: Main bet's last step flat (E488 karabas 16 v 13/13) with strategy step already asked → stop at PLAN, 1-step no-job diagnose feeding strategy; check old diag covers half
metadata:
  type: feedback
---
When the main bet's last in-budget step comes back flat and a strategy (think) step is already queued, stop the
experiment at this PLAN with a lesson naming the failing part, and give the builder a 1-step no-job diagnose whose
tables the strategy step needs (E488 → E489: freed/lost connections vs held bus, per board). Do not open a new core
bet ahead of the strategy step.
**Why:** the builder would otherwise idle a cycle, and a new core exp would pre-empt the strategy decision.
**How to apply:** run `exp similar` first — E314 had already split bus vs non-bus opens (61 of 205), so the bead only
re-counts it; spend the step on the unanswered split. Related: [[plan-diag-done-carry-directive-new-exp]].
