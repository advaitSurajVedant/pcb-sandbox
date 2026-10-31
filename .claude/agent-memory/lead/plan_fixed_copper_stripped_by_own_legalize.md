---
name: plan_fixed_copper_stripped_by_own_legalize
description: Pre-laid copper survives Freerouting but our own legalize strips it (E274 s1 28/63; E279 s2 gate PASS 4/68 FR halves yet final 49 unconnected vs 0, 520 segs deleted) → gate on the FINAL board
metadata:
  type: feedback
---
Pre-laid "fixed" wires written as protect in the DSN survived the SES import 63/63, but our legalize stage removed 28 of them (E274 s1, srambo), and the ribbon was laid along the narrow pin row's normal instead of toward the wide row, so the bar (class b spread 1571 -> 1576) tested nothing.

**Why:** each earlier pre-lay test (E214, E253, E258, E261, E271) also lost copper somewhere between laying and the final board; a NO-GO before survival is counted judges a part that was never there.

**How to apply:** any spec that pre-lays copper names its geometry (start, aim point, end) in coordinates the builder can check, and its check includes survival per stage (after import / legalize / final) plus a part A that says why lost pieces were removed. A first NO-GO where the built part differs from the spec gets one re-test step, not a stop (see [[plan_join_spec_simplified_check_impl_before_stop]]).

Third time, E284 → E288 (10-31): I wrote E284's split and E288's finisher spec without the per-stage survival this rule asks for. E288 s1 found karabas gated lanes 357 laid → 262 import → 119 legalize → 2 reroute → 2 final, so E284's "laned bundles lose length" and E288's join test both judged copper that was gone. Before ANY spec that reads lane/ribbon/pre-laid results on the full board, make lane mm per stage line 1 of part A (scripts/e288_chk.py does it). E289 now names the removal reason per stage.

Again in E279 s2 (10-31): the gate I wrote counted Freerouting's unrouted halves only (4/68 PASS), while the final srambo board had 49 unconnected vs 0 off after legalize deleted 520 segments (likely the full lane restored over FR's joins). Every pre-lay gate must include the final-board unconnected count, on vs off, not only the FR stage.
