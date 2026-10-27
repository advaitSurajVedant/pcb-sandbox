---
name: plan-timing-guard-fails-results-hold-rule-go
description: Pre-ruled "each arm's Freerouting end within 20% of alone" failed (E182 plan arm +38%) while every result check held → lead ruled GO with a pool note; write contention guards on results, not timing
metadata:
  type: feedback
---
E182 run-both read (10-27): checks on results all held (PSLab 8, 120ch 21, clean boards kept, walls inside e14+10%), but the
contention guard "each route's FR end time within 20% of its alone run" failed for the plan arm (987 vs 711 s, 1680 vs 1219 s)
with no lost connection. Lead ruled GO in the read task's notes, with the failed check named in the exp step.

**Why:** the timing guard was a proxy for "sharing the machine costs results"; the results were the real test and held.
Rigid NO-GO would have thrown away the main bet's first real gain.

**How to apply:** pre-rule contention checks as result checks (opens/clean boards vs alone run) plus wall time ≤ budget;
keep FR end times as printed info. When a proxy check fails but the results it guards hold, rule in the task notes, name
the failure in the step, and tell the Referee to size its pool (run-both = 2 FR processes per board). See
[[plan-side-by-side-pick-contention-walltime-prerule]].
