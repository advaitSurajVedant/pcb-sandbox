---
name: plan-diagnose-class-check-layer-field-sharpens-fix
description: When a diagnose table lands in a broad pre-ruled class (E129 "pads/edge -> lane pitch or exit side"), count the dump's other fields (layer, hit net) before writing the fix; E129's 91/91 on F.Cu of a 2-layer board named a layer fix instead
metadata:
  type: feedback
---
A diagnose's pre-ruled class can name a fix too broadly. E129 (2026-10-26): 91/91 dropped ribbons/tails hit another net's pad at dist 0 = class (iv) "lane pitch or exit side". One Counter on the dump's `layer` field showed all 91 on F.Cu and `lab autopsy layers` = [F.Cu, B.Cu]: the ribbons are drawn on the SMD pad layer, and E121's in-pad vias already allow a layer change, so E130 = draw ribbon on the layer that clears pads (half-pitch shift as fallback).

**Why:** the pre-ruled wording was written before the data; the dump's fields say which variant of the fix fits.
**How to apply:** at the PLAN after a diagnose, run a 1-call Counter over the dump's fields (layer, hit net, kind) and check the board's layer count in runs/autopsy/<run>/<suite>/<board>.json `layers` before the exp new. Related: [[plan-builder-stage-counter-misread-check-log-line]].
