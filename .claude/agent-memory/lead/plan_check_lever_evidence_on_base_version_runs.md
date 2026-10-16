---
name: plan-check-lever-evidence-on-base-version-runs
description: Before speccing a change on version B from a lesson measured on version A's runs (e.g. "the first pass eats 214-235 s"), check the number on B's stored Referee runs first
metadata:
  type: feedback
---
A lever's evidence must come from the base version's own runs. At PLAN c20261016-000437 I specced fr-keepout-v33
(stop Freerouting's first pass early, base v30) from v32's table, whose "214-235 s" came from runs of v25's command.
On v30 r1 the near boards finished that pass in 2-70 s and had 206-274 s left; the builder's precheck closed it
negative after 1 step (cheap only because the spec had a precheck).

**Why:** a lever borrowed from another base wastes a 2-step block and a window step.
**How to apply:** at PLAN, one jq over the base version's Referee results.jsonl for the lever's field (time:
`candidate_info.reroute.remaining_s`, `candidate_info.total_s`) on the target boards before writing the spec; keep
a no-routing precheck as step 1 anyway. Related: [[plan-cluster-from-stored-routes-rescored]].
