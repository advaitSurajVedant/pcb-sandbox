---
name: plan-own-pick-check-needs-stored-argv
description: "Pipeline's own pick" check must replay the argv that made the kept layouts, not a function default (E599 pick check, 12-08)
metadata:
  type: feedback
---
A check of "what the pipeline picks by itself" must first find the stored command/log that made the record layouts.
E599 12-08: builder proposed place_search.search(copper_contact=True, trial_router=v21); v21 was only the default.
Record = kept joint-search-v5 e12 layouts (Thinker placer 229 s); Referee joint-search-v10 rows only copy them (0.03 s);
the version map (16-setting pool + ranking) did not match pick_order.md (state0/icm4/spread chain read from code).
**Why:** a default-arg replay measures another pipeline; E575 step 2b was bitten by the same default pin.
**How to apply:** bead step 0 = print stored argv per board; mode = that argv + only the change under test; offline gate
(record sha among states with the change off); explicit "not measurable" exit that unblocks the Referee. Related
[[plan-same-sha-with-pinned-variant]].
