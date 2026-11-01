---
name: plan-fixed-bundle-ceiling-per-board
description: Before another fixed-lane core run, check the designer-copper ceiling (E227) for that board; karabas fails even with the designer's copper, P8000 gains (8 vs 18)
metadata:
  type: feedback
---
E227 fixed the designer's own bundle copper and let Router v40 route the rest: P8000 8 opens vs v40 18 (wire-blocked 14 -> 1); karabas failed at layer changes. I still spent E298-E312 (about 12 core experiments) on karabas and srambo with our own fixed lanes. E312 ended it: 32 of 38 karabas lane nets block opens or are open themselves right after Freerouting (22 block 50 opens, 23 open, 13 both).

**Why:** a board where even the designer's copper fixed does not help can't be won by our fixed lanes; the ceiling test answers that before any lane work.

**How to apply:** pick the board for a fixed-lane (plan-first) core run from a ceiling that beats v40 (P8000 now, E313). If the ceiling fails on a board, attack it with layer changes in the plan, not lanes. Related: [[plan-fixed-copper-stripped-by-own-legalize]], [[plan-stop-chasing-one-open-go-to-biggest-loss]].
