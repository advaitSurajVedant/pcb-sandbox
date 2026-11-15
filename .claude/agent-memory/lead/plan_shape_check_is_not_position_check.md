---
name: plan-shape-check-is-not-position-check
description: E557 "DSN pads = KiCad" compared padstack shapes + one global mirror sign; E558 then showed FR vias of 2 nets on the same VCC pads -> per-break position check (E559)
metadata:
  type: feedback
---
A diag that says "pads equal" may have checked shapes, not each pad's placed position. When two unrelated nets drop vias on the same pad (Aleste R18-2/R19-2 VCC, E558), the router sees that spot as empty: measure each break pad's centre/size in the router's frame against KiCad at 0.1 mm, with non-break pads as control (E559).
**Why:** E557 closed the DSN-pad question on a shape + global sign check (29 v 812 overlaps); E558 refuted the clock-cut idea and the breaks still pointed at pads.
**How to apply:** before accepting "export equals KiCad", rg the lesson for what was compared (shape, layer, position, per break or global). Aleste is 2-layer (F/B), so inner-layer padstack theories don't apply.
