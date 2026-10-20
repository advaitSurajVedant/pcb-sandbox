---
name: review-write-waiting-for-owner-when-condition-met
description: REVIEW whose last side task closed with a [human] question open and no ready task for any role — write WAITING FOR OWNER in the REVIEW, don't leave it to the next PLAN
metadata:
  type: feedback
---
If the PLAN's Next line says "once <task> is closed, WAITING FOR OWNER" and the REVIEW finds that task closed, no
ready task for any role, and no human answer, write the "WAITING FOR OWNER: <question>" line at the top of Now in that
same REVIEW. Add any other [human] question that the closed task's numbers make possible (one question per line).
**Why:** program.md says "No waiting cycles". Left to the next PLAN, it costs a full empty cycle (PLAN about 30 turns,
plus builder and Referee sessions that do nothing). Lead sessions were already 73% of the day's cost (c20261020-081238).
Done at REVIEW c20261020-091402, after pcb-5hdy.
**How to apply:** check bd ready for every role first; tools/pcb greps the first line matching
`^[ >*_-]*WAITING FOR OWNER:` (300 characters shown). Rewrite Next so the next PLAN removes the line first once the answer
is in. Related: [[plan-time-share-arithmetic-then-park-and-wait]].
