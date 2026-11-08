---
name: plan-pin-seal-finisher-grid-e265-repeat
description: E422 found 4/6 section-repair misses sealed at the pin by the finisher's 0.7 max-class gap; builder's "per-class clearance" fix is E265 arm B (12 paths, 0 legal) → scope to pad region, read E265 reject rules first (E423)
metadata:
  type: project
---
E422 (11-07): of 6 opens lift-relay/shove couldn't close, 0 neck walls, 4 sealed at a pad in the finisher grid
(effective_clearance = max over net classes, 0.7; poncho GND opens at its own 0.2), plus our pour stage kept a
whole-layer zone of a non-power net (poncho Net-(R14-Pad2) on BOTTOM) because pour.py accept() only asks "closes >=1
open, no new error". Builder suggested per-class clearance everywhere — that is E265 arm B (12 found, 0 legal).

**Why:** repeating a global gap change re-runs a known failure; the new part is scoping it to the pad-escape region.
**How to apply:** E423 s1 reads E265's reject rules before changing code. `lab.py exp new --bugfix` takes a text
argument ("<what is broken, evidence>"), not a bare flag (rc 2 otherwise). Pour tally decides a pour.py bugfix exp.
