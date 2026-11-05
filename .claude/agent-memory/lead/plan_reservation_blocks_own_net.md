---
name: plan-reservation-blocks-own-net
description: E360 lane reservation cut its class 37% but a ~0 "own_net_legs(bug)" class jumped 5->2709 mm; reserved window excluded only the current wire, not its net
metadata:
  type: feedback
---
When a mechanism that blocks space for "other" items makes a near-zero bug class jump, grep the exclusion line first
(E360: `j != LEGK[0]` excluded the wire, not the net's other wires) before calling the idea dead.
**Why:** E360 full read 11-04: own-bundle 5590->3516 mm but own_net 5->2709, sbs .197->.158; idea vs bug unclear.
**How to apply:** extend once (+2: inline 2-board check, then one full re-run), same gate; fail = stop. See [[plan-partial-fix-shifts-class-stop-open-new]].
