---
name: plan-plateau-cluster-check-budget-delta-and-dsn-clearance
description: PLAN at a plateau: before naming a "time-bound" cluster, compare the same boards' opens at the old vs new budget; before a "room" lever, compare the DSN clearance to the class clearance (script)
metadata:
  type: feedback
---
At a plateau, a cluster named "time-bound" from pass curves (count still falling at the cap) must also show fewer
opens when the budget grew; if the bigger budget left them equal or worse, it is not a time cluster, so don't name it.
For "stuck for room" boards, check that the spacing handed to Freerouting isn't stricter than the rules: count
`(clearance N)` in the work folder's fr-work/board.dsn against routed.kicad_pro's class clearance (runs/lead/clr_check.py).

**Why:** c20261020-171043: fr-time600's "time-bound 3" had 64/68/73 opens at 600 s vs 64/55/59 at 300 s, and the DSN
clearance equalled the class clearance on all 4 room-bound boards, so neither cluster had a lever; I opened a new line
(Freerouting 2.5.0, approved 10-08) with an early park instead of a 7th step on the old line.

**How to apply:** two reads of stored work folders, no routing; Bash `for` loops are blocked by the guard, so write
the check under runs/lead/. Related: [[plan-check-lever-evidence-on-base-version-runs]], [[review-last-line-parks-ask-human-with-default]].
