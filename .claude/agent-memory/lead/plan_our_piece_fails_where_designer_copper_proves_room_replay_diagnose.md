---
name: plan-our-piece-fails-where-designer-copper-proves-room-replay-diagnose
description: PLAN when a diagnose shows our piece (bus core) lays almost nothing where the designer's copper proves room exists, and 3 slots are full — stop it, open a 2nd diagnose that replays the designer's copper through each of our piece's rules
metadata:
  type: feedback
---
When a diagnose arm shows our own piece fails (E086: bus core laid 2 of 226 bus nets, "no_path_room"/"no_path_cap"/
"walls_off") on boards where the designer's copper of the same nets finishes clean, and the 3 slots are full (main bet
still scoring at the Referee): `exp stop` the diagnose with the per-board numbers and reasons, skip its pre-planned
launch (it would equal the baseline), and open a 1-step diagnose (`--lever diagnose`, --directive, --why-new) that
replays the designer's own wires through each rule of our piece (grid, clearance/width, cap, corridor, walls, layer)
and counts which rule rejects them. Pre-rule: one rule rejects >=50% of nets on 2 of 3 boards -> that is the fix.
Order it ahead of the other p0 with `bd dep add <other> <new>` and drop stale STEP 0 launches by --append-notes.

**Why:** "no room" where the designer fit the wires means a rule of ours is wrong, not the board; a fix spec without
knowing which rule repeats the core's 8-in-a-row no-gain streak. The fix opens as main bet when the scoring slot frees.

**How to apply:** E086->E087 2026-10-24. Related: [[plan-ceiling-rule-met-slots-full-diagnose-bridge]],
[[plan-builder-one-task-per-step-block-the-other]].
