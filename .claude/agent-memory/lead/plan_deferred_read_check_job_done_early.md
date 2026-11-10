---
name: plan-deferred-read-check-job-done-early
description: A read bead deferred to ETA+30m can sit idle after the job finishes early; at each PLAN run gpu-run --status and undefer if done
metadata:
  type: feedback
---
At PLAN, for every deferred builder read bead, run `tools/gpu-run --status <job>` first; if finished, `bd undefer` it and add a note with the job id and the informational out.log numbers.

**Why:** E497 (11-10): read bead deferred to 16:50Z, the 2-arm 120-channel job finished in ~20 min (launched 07:31); without the undefer the builder would have idled a whole cycle.

**How to apply:** step 4 of PLAN, before writing STATUS. Related: [[plan-long-job-defer-read-bead]].
