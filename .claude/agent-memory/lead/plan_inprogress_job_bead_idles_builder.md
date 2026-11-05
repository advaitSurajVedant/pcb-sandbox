---
name: plan-inprogress-job-bead-idles-builder
description: A builder bead left in_progress while its gpu-run job runs makes the builder poll it each step and skip the ready task; set it blocked at launch
metadata:
  type: feedback
---
When a builder bead launches a job and stays in_progress, the builder's start rule (in-progress first) makes it
re-poll that job every step and never take the ready task, even at p0 (E375 pcb-85s1e vs E376 pcb-frelc, 11-05 c063821;
same as the 10-27 lesson plan_idle_rounds_defer_inprogress_and_dep_ready).

**Why:** a notes line "take X now" is not read before the in-progress check.

**How to apply:** at the PLAN after a launch, `bd update <job bead> --status blocked --append-notes "reopen when <job> ends"`,
check `bd ready -l role:builder` shows the next task, and reopen the job bead at the PLAN that sees the job finished.
