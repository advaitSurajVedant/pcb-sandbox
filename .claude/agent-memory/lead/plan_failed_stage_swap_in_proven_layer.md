---
name: plan-failed-stage-swap-in-proven-layer
description: When a 2-stage idea fails at stage A (E201 FR alone kept 1/19 bundles) but an older exp's stage A worked (E200 laying 19/19), next exp = proven stage A + the new stage B, one change from the old exp
metadata:
  type: feedback
---
A 2-stage experiment that dies on its first stage still proves its second stage's mechanics (E201: merge as movable wires, DSN type route). If an earlier experiment had a working first stage but a bad second (E200: ribbons 19/19 side by side but FIXED), the next experiment joins the two, so it differs from the old one by one change (fixed -> movable).
**Why:** 10-29 E201 stop rule hit at step 1; E202 reuses E200 laying + E201 merge, prep is foreground, launch chained to the slot freeing.
**How to apply:** at a pre-ruled stop, read which parts the failed exp verified (handoff numbers) and look in the directive's past exps for a working counterpart before inventing a new stage A. [[plan-prelaid-copper-shifts-cause-to-via]]
