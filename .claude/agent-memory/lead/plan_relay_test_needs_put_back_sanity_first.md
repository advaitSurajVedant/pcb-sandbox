---
name: plan-relay-test-needs-put-back-sanity-first
description: An order/pick test on a re-lay engine measured the engine (E132 finisher failed the 1st window wire 31-33x); next exp's step 1 = put-back sanity arm before any order compare
metadata:
  type: feedback
---
When a re-lay/rip-up test misses its gate and the builder's JSON shows the engine failing the FIRST wire of most
windows (E132: laid_first_conn_fail 31 on P8000, 33 on karabas-nano; finisher at default clearance 0.2, 0.08 mm cells),
the test measured the engine, not the idea. Stop per the pre-rule, and the follow-up (E134) puts a sanity arm first:
lift each window and re-lay it in the original order; >=80% put back with 0 new DRC to go on, <50% stop naming the rule
that walls the first wire. Builder's suggestion "Freerouting on the window" was excluded (FR step frozen; windows are
a frozen setting).

**Why:** E127 and E132 both ran on the finisher grid and both "lost" (5 and 7 of 62); without a put-back check the
lesson would wrongly blame the bundle shift / the order.

**How to apply:** any new exp that compares orders, picks or moves through one of our engines gets a put-back
(identity) arm in its step-1 check. Read the step JSON's per-board failure counters (laid_first_conn_fail etc.),
not only the gate total. Related: [[plan-same-part-fails-across-fixes-oracle-input-diagnose]].
