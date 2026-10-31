---
name: plan-wide-reroute-no-better-than-own-path-tighten
description: E264 post-route wide-wire re-route kept 0/35 buses and, where it fit, kept less mm than v40's own path → stop wide stand-ins; next main bet tightens v40's own wires in place (E266)
metadata:
  type: project
---
Wide stand-ins failed pre-route (E258/E261 crowding, split 4/36) and post-route (E264 s1, 2026-10-31: srambo+Control 0/35 kept; corridor >15 nets 12, no stand-in at full clearance 12, split broken 8/9 on Control, routed+split 5 of which 4 kept <= v40's mm and +100..230 DRC).

**Why:** the stand-in path itself is not better than Freerouting's own path, so fixing split/DRC parts has a low ceiling.
**How to apply:** don't open another wide stand-in variant. E255 says 49% of lost bundle mm is same layer but apart → E266 measures loose vs interleaved vs diverged first (stop if loose < 400 mm), then tightens in place without rip-up. If loose is small, the next idea must handle interleaved (lane swap) or diverged, not re-lay. See [[plan-prelaid-lost-fifth-time-bundle-after-route]], [[plan-copies-into-finished-board-reserve-room-during-route]].
