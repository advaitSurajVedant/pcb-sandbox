---
name: plan-exit-stubs-worse-spread-is-same-side
description: E271 unfixed exit stubs on the right side/layer made bundling worse; 80% of FANOUT is same-side spreading, so exit-side models lose their use; diagnose spread cause before another laying fix
metadata:
  type: project
---
E271 (10-31): unfixed 3-6 mm exit stubs on the bundle-only board: FANOUT 2563->2844 mm, kept 1659->1774 of 2844, opens 0->3; Freerouting ripped 35% of stub mm with nothing else on the board and turned at the stub ends. A0: 80% of FANOUT mm is same-side spreading, exit side 14%, layer 6%.
**Why:** Freerouting's own per-net paths (and its optimizer, which rips unfixed wires even on an empty board) spread neighbours; fixed ribbons cost completion (E200 49 vs 22 opens).
**How to apply:** stop a learn exp whose only use was a failed core exp (E272 stopped unrun). Before another laying fix, split spread mm by cause (E273: obstacle between / unequal pin pitch fan / just over limit) and aim the core exp at the largest. Unfixed wires handed to Freerouting are not kept. See [[plan-prelaid-lost-fifth-time-bundle-after-route]].
