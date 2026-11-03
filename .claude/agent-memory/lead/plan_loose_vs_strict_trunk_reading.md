---
name: plan-loose-vs-strict-trunk-reading
description: A diagnose bar on "designer runs X as one trunk" passed only on a loose reading (E320: connected same-layer copper 170/177, straight 0) -> write the reading into the check and gate the follow-up offline (E321)
metadata:
  type: project
---
E320 (11-03): "trunk past 3+ chips" met 170/177 as connected same-layer copper without vias, 0/177 as a straight
collinear run (the designer zigzags between DIP pads). A chained net's copper always touches its chips, so the loose
test is close to tautological; the useful numbers were the first obstacle (other-net pad 145/177) and the layer (back).

**Why:** a diagnose check worded on a shape ("trunk") lets the builder pick the reading; the lead then decides afterwards.
**How to apply:** name the exact test in a diagnose check (connected? straight? side by side?). When a bar passes only
loosely, start the follow-up with an offline gate (E321: >=120/177 laid, lanes-only DRC 0 shorts) before any long route.
Related: [[plan-chained-chip-groups-one-trunk]], [[plan-ceiling-passes-own-lay-fails-gate-coverage]].
