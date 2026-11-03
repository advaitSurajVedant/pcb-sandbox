---
name: plan-lay-arm-layer-set-vs-baseline
description: Before reading a lay change as no-gain, check it ran on the same layers as its baseline (E322 negotiation B.Cu only 62/177 vs E321 B+F 67; whole chain forced on one layer)
metadata:
  type: feedback
---

A lay experiment's step can change two things at once without saying so: E322 s1 added negotiated congestion but ran
LAYERS=B.Cu only, while E321's 67/177 baseline used B+F; and chain_trunk.py lays a whole chain on one layer, so a
through-hole bus (free layer change at every pin) had half its capacity.

**Why:** the 62 vs 67 read like "negotiation does not help" when the arm also lost a layer.

**How to apply:** at PLAN, when a lay/route step misses its gate, compare its layer set, grid and time with the
baseline it is judged against before writing the lesson; spec the next step to fix the mismatch first (E322 s2:
per-wire layer at through-hole pads). Related: [[plan-one-track-pad-gaps-negotiate]].
