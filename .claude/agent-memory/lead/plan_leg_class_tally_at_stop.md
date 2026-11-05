---
name: plan-leg-class-tally-at-stop
description: When a bus-lay exp fails its gate, tally the lay's legs348.jsonl loss classes per arm at PLAN (E359: walled 8411->947 mm, own-bundle legs 6687 mm now top) to aim the next core exp
metadata:
  type: feedback
---
Stopping a lay experiment: tally lost legs by class from runs/builder/<exp>/lay/work/<board>/<arm>/legs348.jsonl
(classes from scripts/e352_table_cls.py lcls) in one small script under runs/ (heredoc and $vars are blocked by the
sandbox checker: Write a file, then run it). E359 SW1T: ok 45683 mm; lost own-bundle 6687, other bundles 1803, walled 947.
**Why:** fixing one class shifts the top class (walled → own-bundle legs, E348's 6146 mm class back); the next exp needs that number for --target.
**How to apply:** at the PLAN that stops a lay exp, run the tally, put the top class + boards in the new exp's target. See [[plan-partial-fix-shifts-class-stop-open-new]].
