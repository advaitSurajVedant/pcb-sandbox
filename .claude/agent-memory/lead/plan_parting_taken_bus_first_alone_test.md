---
name: plan-parting-taken-bus-first-alone-test
description: E268 parting classes TAKEN 53% / FANOUT 37% (TAKEN classed first, big pairs part 0.1 mm from pad) → E270 bus-first FR order with an ALONE stop line that separates room from fan-out
metadata:
  type: project
---
E268 (10-31, 1 step): of 5833 mm diverged bus-pair length (srambo, karabas, Aleste, Control; v40 e14-c2), TAKEN 3068 (Aleste 1926), FANOUT 2151, OBSTACLE 453, WANDER 162. Band fillers = other bus members (karabas D2-D6/A12, Aleste MA3-6) + Aleste VCC/GND. Rule (>=50%) picked bus-first order → E270: FR routes bundle nets alone, then the rest with them rippable (plain width; differs from fixed pre-laid E216/E253 and wide stand-ins E261).

**Why:** class order put TAKEN first, and the biggest TAKEN pairs part 0.1 mm from the pad, so TAKEN may hide fan-out; 7 earlier pre-laid variants lost.
**How to apply:** at E270 s1 read the ALONE ratio first: < 1.2x v40 kept mm means FR parts buses even with the board to itself → stop E270, next exp attacks FANOUT (pin escape order), not order. Pass → s2 SEQUENCE needs a gpu-run of router/ code (part B). Related: [[plan-post-route-tighten-reaches-loose-share-only]], [[plan-prelaid-lost-fifth-time-bundle-after-route]].
