---
name: plan-park-clause-count-boards-where-lever-holds-most-opens
description: Write a data step's park clause on boards where the lever's nets hold MOST of the opens (could turn clean), not boards with any open there
metadata:
  type: feedback
---
A park clause "the lever's nets hold an open on fewer than N boards" passes on boards that can never turn clean.
pin-rows step 1 (pcb-3i4h, 2026-10-20): 5 of 14 boards had an open on pin-group nets, so the line went on, but
ExG (14 of 44) and stm32f407riser (13 of 47) keep 30+ opens elsewhere; only 3 boards could turn clean, about the
gain bar of 2.

**Why:** the gain bar counts clean boards, so a board counts only if the lever can remove all its opens.
**How to apply:** in a data step's park clause, count boards where the lever's nets hold at least ~2/3 of the
opens (or all), and compare that count with the line's gain bar (park if below it). Related: [[plan_test_lever_inertness_before_building]].
