---
name: plan-foreground-spec-check-route-runtime
description: Before speccing a "foreground pool" of full routes, read the boards' past runtime_s; a foreground call ends at 600 s (E204 PSLab/120ch 1150-1600 s)
metadata:
  type: feedback
---
A foreground builder script of full routes only fits if each route ends well under 600 s (the Bash call limit).
E204's first spec (PSLab + 120ch, 4 routes, pool 4, "no gpu-run, E202 holds the slot") was infeasible: E199's
arms.json showed runtime_s 1145-1594 s per route under e14.

**Why:** the builder would hit the call timeout and kill the routes, losing the step.

**How to apply:** when the job slot is held, read the target boards' runtime_s (runs/builder/<exp>/arms.json or the
run's results.jsonl) first. Over ~500 s: split into a build+check+committed-launcher step now and a launch task
deferred to the holding job's end (bd dep on the build task, --defer +Nh, read defer_until back). Related:
[[plan-job-slot-held-dry-foreground-capped]], [[plan-sequential-arms-job-pool-and-chain-slot]].
