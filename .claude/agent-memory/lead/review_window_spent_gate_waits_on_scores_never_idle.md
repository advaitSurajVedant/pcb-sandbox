---
name: review-window-spent-gate-waits-on-scores-never-idle
description: REVIEW where a line's last window step registered nothing but earlier versions are still unscored (one behind a human bump) - gate due, pre-rule every outcome, send the builder to Never idle
metadata:
  type: feedback
---
When the line's window step 6 of 6 closes with nothing registered, but versions built earlier in the window are still
unscored (a confirm run going, a screen waiting for the human's release bump), write "GATE DUE, not decided" (not a
park, not the plateau cluster): pre-rule each outcome in the ledger row (both no = park; old version yes = champion +
since-gain recount from its BUILD step, often a plateau at once; new version gain = its confirm runs), and say "no
builder step on this line meanwhile". Point the next PLAN to Never idle (the parked line whose reopen clause names it).

**Why:** c20261021-212905-c1: v37 confirm (r3 about 01:00) and v38 (pours, needs e11 bump) pending; the builder had no
ready task, and a human bump can take a night, so waiting would idle the builder for many cycles.
**How to apply:** same for a protected budget used up while the deciding screen still runs (bcvs step 12 of 12,
2026-10-23: read 3 h away, park near-certain) - point the PLAN to the owner-question default's first step, not idling.
Also add a plain [human] line for the bump request so the human sees it in STATUS. Related:
[[review-plateau-cluster-from-rows-and-pending-gap]], [[review-write-waiting-for-owner-when-condition-met]].
