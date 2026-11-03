---
name: plan-ceiling-passes-own-lay-fails-gate-coverage
description: Designer-copper ceiling halved non-bus opens (E315 Aleste 170->61) but own lane lay covered 42/116 nets, 0/11 rows -> new exp fixes lay coverage, gated before any route
metadata:
  type: feedback
---
When a designer-copper ceiling passes big (E315 Aleste: 61 unconnected vs v40 170; 0 on bus, other nets 121 -> 61), but our own lay misses its coverage stop line (42 of 116 bus nets, 0 of 11 via rows; 43 of 57 groups skipped as run_short, rows fail no_straight), stop the experiment with both numbers and open a new one that fixes the lay. Gate the multi-hour route on coverage (>= 90 nets, >= 6 rows, DRC 0, dsn mm per net) first (E318).
**Why:** the ceiling run takes 2.75 h on Aleste, and a route with a third of the bus laid can't show whether the ceiling's gain is reachable. The ceiling read itself was a 2-call python check at PLAN, not a builder step.
**How to apply:** do ceiling reads at PLAN (copy.json per_net as the bus set and autopsy list nets). Spec the no-routing coverage step to run beside the next job launch, in the same builder step. Related: [[plan-fixed-bundle-ceiling-per-board]], [[plan-partial-rows-decide-diagnose-early]].
