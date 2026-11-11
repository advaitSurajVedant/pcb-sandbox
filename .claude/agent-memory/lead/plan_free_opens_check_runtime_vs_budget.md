---
name: plan-free-opens-check-runtime-vs-budget
description: When a verdict says "router out of time", compare autopsy runtime_s with the e14 budget record before believing it (E413 v67 → E505)
metadata:
  type: feedback
---
Referee wrote "free-cause opens, router out of time" for v67, but autopsy runtime_s v eval/budget_records/dev-v2-rs2-e14.json showed ExG 1826/2298, P8000 1630/2178, srambo 720/792: the router quit early, not the clock. Opened diagnose E505 (stage timeline, 4 branches incl. LEGALIZE-LOSS from E146).

**Why:** the time lever is 7 fails in a row; a wrong "clock" reading would send work to budget raises instead of the stage that quits.
**How to apply:** for any free-cause rise, tabulate free opens + runtime/budget per board per run (one python one-liner over runs/autopsy/*/<suite>/*.json) first. Also: `lab.py exp new` stores the exp even when it prints similar matches — a second call made a duplicate (E504/E505); check `exp list` after one call. Cause labels move between identical-input runs (P8000 wires 13 → free 11): gate on total opens.
