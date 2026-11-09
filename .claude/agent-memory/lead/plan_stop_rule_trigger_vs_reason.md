---
name: plan-stop-rule-trigger-vs-reason
description: E474 s3 tripped the "none lays 24/24 -> stop" rule but row 2 (per-wire + hug, 21/24, 0 clash, x11 sbs) refuted the rule's reason; extended once to test the untested half (our fans + hug)
metadata:
  type: project
---
A stop rule fires on its trigger, but check that the data still supports its stated reason. E474 s3 (11-09): rule "none lays 24/24 -> search is the part, stop"; row 2 per-wire A* + hug bonus between designer fans laid 21/24 with 0 clashes and 111 mm vs plain 10 mm, so the search was not the part. Extended +1 (hard stop) for the one unmeasured control: OUR fans + hug lanes, plus mid-route vias.
**Why:** stopping would have lost the first lane method that worked; following the builder's "extend for lanes" would have deferred fans again (E467/E469/E472 all named fans).
**How to apply:** on a tripped rule, ask which half is still untested for the exp's own hypothesis; spend the extension there, not on polishing the oracle side or weight sweeps (E213 weight 1-20 failed). Related [[plan-oracle-contaminated-by-known-bad-half]].
