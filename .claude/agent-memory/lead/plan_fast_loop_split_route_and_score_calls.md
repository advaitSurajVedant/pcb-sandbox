---
name: plan-fast-loop-split-route-and-score-calls
description: Builder foreground fast loop whose lever can use the full 600 s budget (retries) -> spec a route-only call and a score-only call, each under the 10-min Bash limit
metadata:
  type: feedback
---
When a lever adds time-gated retries (post-retries, retry-left) the route can run near the 600 s budget; inline scoring
(v45t_fast.py scores in the same process) then pushes one foreground Bash call past 600000 ms and kills every run.
Spec the copied fast script with a route-only mode and a score-only mode: call 1 routes all boards, call 2 scores.
Also check that a stacked opt-in stage runs inside the retry's own try (pcb-vmu9: _post_retry skipped the trim).

**Why:** background runs die at step end and detached children die with the sandboxed command, so foreground is the
only safe fast loop; its hard limit is the tool's 10-min timeout. Time check first: 600 - total_s >= 1.5 x seg + 60.
**How to apply:** any builder fast-loop spec where a board's stored runtime_s + the lever's extra time nears 600 s.
Related: [[plan-fast-loop-job-by-stored-runtime-and-new-candidate-id]].
