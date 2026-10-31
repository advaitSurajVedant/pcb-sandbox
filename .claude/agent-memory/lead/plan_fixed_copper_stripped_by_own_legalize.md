---
name: plan_fixed_copper_stripped_by_own_legalize
description: Fixed (protect) pre-laid copper survives Freerouting but our own legalize stage strips it (E274 s1 28/63 srambo), and the builder aimed the ribbon along the pin-row normal, not at the far row
metadata:
  type: feedback
---
Pre-laid "fixed" wires written as protect in the DSN survived the SES import 63/63, but our legalize stage removed 28 of them (E274 s1, srambo), and the ribbon was laid along the narrow pin row's normal instead of toward the wide row, so the bar (class b spread 1571 -> 1576) tested nothing.

**Why:** each earlier pre-lay test (E214, E253, E258, E261, E271) also lost copper somewhere between laying and the final board; a NO-GO before survival is counted judges a part that was never there.

**How to apply:** any spec that pre-lays copper names its geometry (start, aim point, end) in coordinates the builder can check, and its check includes survival per stage (after import / legalize / final) plus a part A that says why lost pieces were removed. A first NO-GO where the built part differs from the spec gets one re-test step, not a stop (see [[plan_join_spec_simplified_check_impl_before_stop]]).
