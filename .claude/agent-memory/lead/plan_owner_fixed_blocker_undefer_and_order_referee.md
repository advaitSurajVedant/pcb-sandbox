---
name: plan-owner-fixed-blocker-undefer-and-order-referee
description: When the owner clears a blocker (eval/VERSION e13), un-defer the parked referee tasks the same PLAN and chain the candidate score behind the release's champion runs; diagnose read met → stop + open the named learn exp same PLAN
metadata:
  type: feedback
---
PLAN 20261025-230702: owner wrote eval/VERSION e13 → `bd undefer` both parked referee tasks (d7l7 release + 3 v40 runs, eq5p v52 score) and `bd dep add eq5p d7l7` so the candidate is scored only after the champion's e13 runs (promotions compare under e13 only). A score already running under the old release (lu5t, e12) is left to finish; note it in STATUS.

Same PLAN: E123 diagnose's pre-ruled read pointed to a learn exp (no plain switch ≥50%) → `exp stop` with the numbers, `exp new` (E125) via runs/lead/*.py, relink every directive the stopped exp carried (D006/D009/D003) with `directive read --exp`.

**Why:** deferred tasks stay frozen until their --until time otherwise; the cycle would idle the Referee for hours.
**How to apply:** first PLAN after an owner answer clears a block: grep deferred tasks (`bd list -l role:referee`), undefer, order with deps. Bash heredocs holding ">=" plus several commands can fail with "Parser skipped input": use Write/Edit instead. See [[plan-owner-blocked-referee-task-defer-lend-slot]].
