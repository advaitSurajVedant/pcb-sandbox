---
name: plan-hold-failing-links-moves-failure-to-neighbours
description: E497 held only the failing links on one layer; they closed but neighbours opened (12->0 targeted, +13 elsewhere) → plan the whole region, gate on total board opens
metadata:
  type: feedback
---
Holding only the links that failed (E497, 120-channel: 11 on B.Cu) closed them all but opened 13 neighbouring links (9 via), 13 v 12 total.
**Why:** the gate counted opens on held links; "no new opens elsewhere" was only a side part, and the builder's mechanism (pad-centre vias wall neighbours) was untested.
**How to apply:** for a region fix, plan every link in the region (designer-pattern oracle arm + rule arm, same job), gate on TOTAL board opens; step 1 = no-job table of what blocks the new opens + designer's per-link layer/via spot (E498). Related: [[plan-failure-moves-downstream-measure-existence]].
