---
name: plan-copies-into-finished-board-reserve-room-during-route
description: Bus copies laid into a finished board fit 0 bundles even with the whole group stripped (E257 s5); next try = reserve room during routing via a wide stand-in net in FR (E258)
metadata:
  type: project
---
E257 (leader + offset copies after v40) kept 0 bundles: 1319 -> 1319 mm once-counted. Stripping the whole bundle still left joins failing (pin->lane 20, lane->lane 37, lane->pin 5) and DRC on srambo (67 new), so room cut from a finished board doesn't fit a ribbon.

**Why:** our own search lost 4 ways (E253 pre-laid, E256 ribbons alone 110 mm, E257 copies), and FR is the only part that negotiates room with rip-up.
**How to apply:** E258 (10-31) gives FR one wide stand-in net per bundle (width k wires, wide via -> via row), then splits it. Read the s1 loss table by part (stand-in not routed / stub / corner / via row / join) before any fix. If FR won't route wide nets (<50%), don't go back to own search for the room. Try lowering the width first or splitting the bundle in two. See [[plan-prelaid-lost-fifth-time-bundle-after-route]].
