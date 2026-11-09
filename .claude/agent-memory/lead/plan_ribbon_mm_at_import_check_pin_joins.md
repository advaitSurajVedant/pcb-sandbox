---
name: plan-ribbon-mm-at-import-check-pin-joins
description: A ribbon plan's laid mm (E465 777/889 at import) hid that every ribbon stopped 1-4.5 mm short of its pins; check end-to-pad joins and pad layer in step 1
metadata:
  type: feedback
---
Planned ribbon length is not a legal ribbon: E465 laid 777 of 889 designer mm, but 38 ends stopped 0.9-4.5 mm short of
pins (26 on B.Cu aimed at F.Cu fine-pitch SMD), so legalize cascaded them away (310, then 63 mm). Took 7 steps to find.
**Why:** the gate measured mm and pad/clearance hits, never "does each wire reach its pin on the pin's layer".
**How to apply:** any lay/plan version's step-1 GO must also count loose ends (not on same-net pad/via/seg) and ends on
the wrong layer for SMD pins; with the stop rule, diagnose the pin-end geometry (designer's vias by the pins, E466).
Related: [[plan-gate-passed-at-stage-but-later-stage-erases]].
