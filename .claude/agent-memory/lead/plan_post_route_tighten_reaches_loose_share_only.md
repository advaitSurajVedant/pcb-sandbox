---
name: plan-post-route-tighten-reaches-loose-share-only
description: E266 post-route slide of bus wires reached only the loose share (701 of ~7227 mm same-layer-apart; srambo planned +124, measured +12) → diagnose where pairs part (E268) before another fix
metadata:
  type: project
---

E266 (10-31): sliding Router v40's bus wires together after the route is safe (DRC 96->96, 0 opens) but tiny: srambo +12 mm counted once vs +124 planned, stop line +30. Split on 4 boards: loose 701 mm, interleaved 693, diverged ~5833 (over 3 pitches or no parallel neighbour).

**Why:** every post-route fix (E264 wide re-route 0/35, E266 slide) acts after the wires already took different ways; the bulk is decided during Freerouting's route. Planned vs measured gap (10x) was not explained (builder guess: counter misses short overlaps).

**How to apply:** before another post-route bundle fix, check which share of the loss it can reach (loose/interleaved/diverged). For the diverged bulk, E268 classes the parting point TAKEN/OBSTACLE/FANOUT/WANDER; the class with ≥50% picks the before-route fix. Related: [[plan-wide-reroute-no-better-than-own-path-tighten]], [[plan-prelaid-lost-fifth-time-bundle-after-route]].
