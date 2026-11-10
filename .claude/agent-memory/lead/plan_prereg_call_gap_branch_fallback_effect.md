---
name: plan-prereg-call-gap-branch-fallback-effect
description: E492 result fell between pre-registered call branches (A 46, P 36 vs bar P<=33) and fallback waste may be an effect of the seed, not a confound; fix the read bead before the builder opens it
metadata:
  type: feedback
---
When a job finishes before its read bead runs, peek at the rows (grep the out.log keys, not a python heredoc with braces: the guard blocks it) and check every pre-registered call branch covers the numbers. E492: A 46 cleared A>=40 but P 36 missed P<=33 though A-P=10 > band 7 → added "SEED GAIN SMALL". Also: "fallback wasted_s > 300 → weak call" fires blindly; fewer FR unrouted means fewer rejected batches, so ask for the FR-stage snapshot (PCB_STAGES=1) to tell effect from confound. Check import vs final wire mm per net before "name the part" (O carried 1 of 3 nets = planner coverage).
**Why:** a builder left to improvise a missing branch gives the strategy step a muddy input.
**How to apply:** at PLAN, undefer the read bead (`bd update --defer ""`) and amend its spec with the missing branch, route_s per arm (all at the clock = time lever), and the snapshot check. Don't open a new core exp when the ending diag is the strategy trigger. See [[plan-crossjob-baseline-same-job-arms]].
