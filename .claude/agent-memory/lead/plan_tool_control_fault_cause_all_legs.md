---
name: plan-tool-control-fault-cause-all-legs
description: When a diag control says a measuring tool is faulty (E612 re-lay tool found 19/40 no-via legs on P8000), spec the cause test on all failing items, not one; own-path-freed is diagnostic only
metadata:
  type: feedback
---
A tool-control TOOL-FAULT (E612, 12-09: P8000 19/40, srambo 24/40, tiny 36/40, long bus legs fail) → next bead tests ALL failing items (41), not the builder's "replay one leg".
**Why:** one leg can't name a cause; "paint own old path free" passes the control trivially and can't apply to the real (via) legs.
**How to apply:** per failing leg, check original geometry in the tool's own obstacle map (collides → name obstacle; not → search fault: grid, pad entry, node/time cap); found rate by length bins; gate fix with 80/80 control before redoing the parent count; redo with a length-matched control and DRC-fail types. Extend the diag once (exp budget --add N --why) rather than exp new (E613 dup risk). Word margin of 1 leg doesn't matter when both neighbouring words lead to the same action.
