---
name: plan_stage_table_needs_seconds_per_stage
description: A variant that loses on opens may lose because a late stage quit at once (E313 P8000 lanes: retry 0.7 s vs plain 1545 s, run used 1222 of 2178 s) — stage tables need seconds per stage, not only opens
metadata:
  type: feedback
---
Every stage table in a read spec lists seconds per stage beside the opens per stage, for both arms.

**Why:** E313 (P8000 fixed lanes) lost 20 vs 12. The opens table blamed legalize (+10), but the retry loop also quit after 0.7 s at 22 open while the plain arm spent 1545 s and cut 18 to 15; the run ended 956 s under budget. Only the seconds showed the second loss, and nobody read why retry quit (11-03).

**How to apply:** when speccing a builder read of an arm vs the plain router, ask for (opens, seconds) per stage; a stage that ends in under a second where the control works minutes is a finding on its own (the "router quits early" time-lever cause), name it in the lesson. Related: [[plan_stage_blame_check_opens_at_prior_snapshot]].
