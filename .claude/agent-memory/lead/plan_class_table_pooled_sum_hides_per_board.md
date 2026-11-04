---
name: plan-class-table-pooled-sum-hides-per-board
description: A loss-class table that matches the pooled gap can still mislead (E348: 3833 of 6870 "walled" mm on d20_tri_r1.0 where the gap was 0; srambo_1 gap 1118, 0 classed)
metadata:
  type: feedback
---
Before naming a diagnose's "biggest class", read the per-board rows: a class can sit on a board with no gap, and
other boards can carry a gap no class explains, while the pooled sum still lands within 3%.

**Why:** E348 (11-04) called "walled by pads/edge" the biggest loss (6870 mm, 40%), but 3833 mm of it was on
d20_tri_r1.0 where the designer replay kept 0 as well (gap 0); excluding it, "own earlier legs" (6146) was the biggest.
srambo_1 (gap 1118) and poncho (gap 2421, 258 classed) were mostly unexplained.

**How to apply:** in the fix spec, ask for the class table also with zero-gap boards left out, and list boards whose
gap is < half classed. Pick the fix by the classes on boards with a real gap. Related: [[plan-compare-same-measure-same-boards]].
