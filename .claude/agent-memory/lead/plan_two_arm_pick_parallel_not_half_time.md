---
name: plan-two-arm-pick-parallel-not-half-time
description: E565 two-price pick GO; harness kills at budget_s and boards use >=92%, so arms run in parallel at full budget, not half+half; builder "q1 lacks field" was wrong board lookup
metadata:
  type: project
---
E565 (2026-11-17) pick-after-routing GO: t1-t3 24.67 v best-of-two v71 37.33; q1 pick 39 v v71 43 v v72 63.
Builder said q1 rows lack unconnected_legal: wrong, q1 holds DIFFERENT boards (ExG, 120-ch, Balthazar, PSLab, nunchuk, poncho, pwm) and the script looked up t-set names.
**Why:** eval/run_suite.py run_command kills the candidate at budget_s; karabas 2038/2178 s, P8000 1928/2094, Aleste to clock, so half+half confounds price with time. Machine 32 cores, Referee jobs 6.
**How to apply:** any multi-arm version = parallel arms, each full budget minus pick margin; pre-register an arm-alone v champion load check. When a builder says a set "lacks" a field, rg the rows myself.
