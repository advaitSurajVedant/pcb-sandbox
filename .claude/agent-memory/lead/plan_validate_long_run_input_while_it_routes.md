---
name: plan-validate-long-run-input-while-it-routes
description: While a multi-hour ceiling run blocks the slot, spend the idle builder step checking its input is what it claims (E315 Aleste a_FIX, 11-03)
metadata:
  type: feedback
---
When a long run (hours) holds the builder's one job slot and the waiting beads can't move, give the builder a P0 no-job
step that checks the running test's INPUT is valid: per net, board copper mm vs what the router's input file got, and
whether it is fixed. E315 Aleste a_FIX (designer bus copper fixed, 4 h budget) used router/e227_handoff.py, written before
E308's hand-off fix (389 mm of copper was missing from Freerouting's input then) → pcb-nb6xn.

**Why:** finding a confounded input after 4 h wastes the slot and a cycle of reads; finding it at hour 1 lets the next
PLAN stop it and give the slot to the main bet (P8000 L, blocked behind it).
**How to apply:** at PLAN, for every running test older than its handoff fix, ask "did the fixed copper reach the
router?" and spec the per-net check before anything else. See [[plan-fr-ignores-fixed-copper-start-at-pad]].
