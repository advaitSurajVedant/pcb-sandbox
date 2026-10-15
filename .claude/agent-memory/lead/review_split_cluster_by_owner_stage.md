---
name: review-split-cluster-by-owner-stage
description: REVIEW of a placement cluster table that says "MIXED, too broad" — split its error types by which stage owns them (placer vs inner router) before fixing the change
metadata:
  type: feedback
---
When a placement line's class table returns a broad MIXED cluster, sub-split it by error type from the stored rows
(cheap, no routing) and ask which stage owns each type. 2026-10-15 (pcb-mufj): annular_width counted on 21 of 24
MIXED place-v2 boards, 12 with no other type: that is the pinned inner router's via ring under e9's per-board rule
sets, not the placer. The placer's own share was the open connections.
**Why:** a placement version can't fix the inner router's vias; aiming placement-v10 at the MIXED cluster would
waste the block, and the router line gets a free cluster hint before its own e9 rows land.
**How to apply:** count per type both "boards having it" and "boards with only it"; mark types the router owns
(via ring/diameter, track width, drill) for the router line; aim the placer's change at opens. Related:
[[plan-cluster-from-stored-routes-rescored]].
