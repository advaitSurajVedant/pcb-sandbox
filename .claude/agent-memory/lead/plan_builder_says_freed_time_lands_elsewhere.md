---
name: plan-builder-says-freed-time-lands-elsewhere
description: PLAN when the builder reports a time switch's freed seconds land in a different stage than the spec said (E108: skipped reroute's time went to fallback+pour, not Freerouting's clock)
metadata:
  type: feedback
---
When a time experiment's build shows the freed time goes to another stage than the spec named (E108, 10-25: Freerouting's
clock already = budget - elapsed - reserve, so skipping reroute refills the fallback/pour reserve instead), decide in
the PLAN from the last read's stage table, not by asking for a rebuild: E105 showed fallback stopped with 20 free opens
and pour timed out, so "as built" was the likelier gain. Record the choice in `exp budget --add 1 --why` (the launch
also needed the extra step), reword the directive's plan, and add to the read task: each later stage's time used vs its
reserve, so a MISS lesson names which stage was still short.
**Why:** a rebuild costs a builder step while the job slot was busy anyway; the read can tell which stage was the limit.
**How to apply:** `lab.py exp budget` takes `--add N`, not `--budget N`. Related: [[plan-time-exp-read-run-log-job-timeout]].
