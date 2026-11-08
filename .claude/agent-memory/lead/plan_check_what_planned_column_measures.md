---
name: plan-check-what-planned-column-measures
description: A diagnose's "planned" column may be measured after post-plan steps (E455 used p2-0.dsn); check the stage before blaming the planner
metadata:
  type: feedback
---
Before accepting "the planner loses X", check which file the "planned" numbers came from. E455 called p2-0.dsn
protect wires "planned"; E456 found the lay itself kept J5->U6 (108.6 mm) and the loss was between plan and pass 2.
**Why:** a wrong stage label sent one diagnose step at bundle detection/chain_trunk, which were fine.
**How to apply:** in a plan-vs-laid spec, name the exact artifact per column (trunk cache from the run's own log,
after snap_ends, p1-0.dsn, pass-1 out, p2-0.dsn). Related: [[plan-stage-snapshots-start-after-fr]].
