---
name: plan-learn-use-check-past-use-attempts
description: Before a "use the trained predictor" exp, look up past USE attempts of that model (E177 forced layer change on E167's top 30: free opens 6->30); exp similar missed it, exp new's related list showed it after creation
metadata:
  type: feedback
---
When a learn bet reuses an existing model (E319 reuses E167's via-open predictor), its past use attempts carry the
lesson that matters, not its training numbers. `exp similar` on the idea text listed E167/E287 but not E177 (the use
attempt: forced early layer change cut 120ch via opens 33->18 but free opens rose 6->30, no design rules in the DSN);
`exp new` printed E177 as related only after creating E319.

**Why:** a spec that repeats the failed action (or its missing-rules bug) burns builder steps.

**How to apply:** run `exp similar "use <model> in the router"` as well as the idea text; put the past use's lesson and
its bug in the bead spec (done for pcb-r450l). Gate the use on an oracle arm first ([[plan-learn-pick-already-best-oracle-gate]]).
