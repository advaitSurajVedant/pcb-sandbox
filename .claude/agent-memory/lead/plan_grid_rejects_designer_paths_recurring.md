---
name: plan-grid-rejects-designer-paths-recurring
description: Lay's coarse grid rejecting the designer's own paths was found 4 times (E087, E116, E193, E338 nopath1 1557) but never fixed in the current lay; replay-designer-through-our-map before another lay idea
metadata:
  type: feedback
---
Before speccing a new bus-lay idea, replay the designer's bus wires through the lay's own blocking map and fix the grid if it blocks them.

**Why:** E087 (10-24), E116 (10-25), E193 (10-28) each found our grid/clearance rules reject the designer's paths; each lesson stayed with its old code. E335-E338 (11-04) then spent 4 learn steps on plan/order/length/wire-by-wire while the lay's 0.25 mm grid (Ww=w+2clr rounded up) still found no single-wire path 1557 times. The cap was below every idea tried.

**How to apply:** when a lay/router rejection count is dominated by "no path" for single wires, open the replay measure (designer copper on cells we call blocked; DRC-clean board should be ~0) as the next step, before any model. E338 step 3 = pcb-yrlz9. See [[plan-oracle-fails-on-lay-move-learning-to-lay]].
