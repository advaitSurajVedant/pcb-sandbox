---
name: plan-square-oracle-boundary-mismatch
description: Designer copper dropped into a lifted square won't join our outside copper (different crossing points/layers) — use lay-alone-with-all-lifted instead (E412)
metadata:
  type: feedback
---
Section line (D015): three lifts in a row (E407, E409, E411) left NunchukRF worse than untouched (2 opens); E411 unlaid 17 -> 25 (E410's "13" was a miscount, really 17).
A "put designer copper in the square" oracle answers no for a trivial reason: designer wires cross the square edge at other points and layers.
**Why:** advisor caught it before I specced it at PLAN c20261107-140501-c1.
**How to apply:** for nets that never lay, first lay them alone with every net lifted (E412) and log stop distance from pads; if they stop at pads it is the recurring grid/pad check ([[plan-grid-rejects-designer-paths-recurring]]), and D015 moves to its scoring half (section vs designer: vias, side-by-side mm).
