---
name: plan_fixed_copper_stripped_by_own_legalize
description: Pre-laid copper survives Freerouting but our own legalize strips it (E274 s1 28/63; E279 s2 gate PASS 4/68 FR halves yet final 49 unconnected vs 0, 520 segs deleted) → gate on the FINAL board
metadata:
  type: feedback
---
Pre-laid "fixed" wires written as protect in the DSN survived the SES import 63/63, but our legalize stage removed 28 of them (E274 s1, srambo), and the ribbon was laid along the narrow pin row's normal instead of toward the wide row, so the bar (class b spread 1571 -> 1576) tested nothing.

**Why:** each earlier pre-lay test (E214, E253, E258, E261, E271) also lost copper somewhere between laying and the final board; a NO-GO before survival is counted judges a part that was never there.

**How to apply:** any spec that pre-lays copper names its geometry (start, aim point, end) in coordinates the builder can check, and its check includes survival per stage (after import / legalize / final) plus a part A that says why lost pieces were removed. A first NO-GO where the built part differs from the spec gets one re-test step, not a stop (see [[plan_join_spec_simplified_check_impl_before_stop]]).

Again in E279 s2 (10-31): the gate I wrote counted Freerouting's unrouted halves only (4/68 PASS), while the final srambo board had 49 unconnected vs 0 off after legalize deleted 520 segments (likely the full lane restored over FR's joins). Every pre-lay gate must include the final-board unconnected count, on vs off, not only the FR stage.
