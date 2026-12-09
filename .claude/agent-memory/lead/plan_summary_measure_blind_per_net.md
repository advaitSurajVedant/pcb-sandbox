---
name: plan-summary-measure-blind-per-net
description: Autopsy needless-via count said 2 on ExG; per-net read found 12 of 20 chip nets hopping to Inner2 (E605). Cross-check summary metrics with a per-net read before planning on them.
metadata:
  type: feedback
---
The autopsy's summary count can be blind where the owner points (E605, 12-08): ExG needless vias = 2, signal_mm_on_planes ours 0.0, yet a per-net read showed 12 of 20 chip-side nets going F.Cu→Inner2→F.Cu where the designer stays on F.Cu. Layer names differ in the same file (In2.Cu in layers v Inner2.Cu in plane_layers): suspect a name-mismatch.
**Why:** the owner's D012 complaint was about ExG; our metric said "no gap" there.
**How to apply:** when the owner names a board and our summary says "met", run a per-net read first (scripts/e605_read.py) and add it as an informational column to the next job's table; a tools/ fix goes by RFC. Also: bd create/update with a description, use --body-file (the $(cat) form is refused by the sandbox).
