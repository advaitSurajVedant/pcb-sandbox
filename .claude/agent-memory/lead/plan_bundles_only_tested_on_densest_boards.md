---
name: plan-bundles-only-tested-on-densest-boards
description: Every bundle test (E216 before route, E223 after route) ran only on karabas-nano and P8000, the densest boards; after both failed by density, E225 runs the same arms on v40-clean boards with room
metadata:
  type: project
---
Bundles failed both ways on the two densest boards: before the route they wall others in (E216 karabas 122-127 opens vs 22); after the route the cheapest ribbon path still crosses 11-18 nets and FR can't put them back (E223 s3: 2/21 karabas, P8000 unchanged). About half the bundles get 0 start cells even on an empty board (two-row connector rows hemmed by own pads).
Next PLAN (2026-10-29 21:45) opened E225: the same two arms on dev-v2 boards v40 already finishes clean, accept only if clean, judged by side-by-side mm (GO >= 25%).

**Why:** the plan's failure may be density, not the plan; no test had separated the two. Reuses existing code (E216 core, bundle_after --cross-cost).
**How to apply:** when a line fails on its target boards in every form, check whether it was ever tried where the obstacle (density, time, pours) is absent before calling it dead. If E225 also fails on clean boards, the start-cell / connector fan-out defect is the next core lever. See [[plan-prelaid-lost-fifth-time-bundle-after-route]], [[plan-room-cut-free-board-path-displaces-too-many]].
