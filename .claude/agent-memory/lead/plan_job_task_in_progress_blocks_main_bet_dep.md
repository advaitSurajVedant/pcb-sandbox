---
name: plan-job-task-in-progress-blocks-main-bet-dep
description: Side task waiting on an unlaunched/background job (E222 19ec) held the main bet (livv) via a bd dep; builder takes in-progress first → drop dep, spec "launch job, then main bet same step"
metadata:
  type: feedback
---
When a side task's step ends with a job to launch or poll (E222 pcb-19ec: timers added, gpu-run needs committed code, so launch slips a step), a main-bet task that `bd dep`s on it waits for the whole job, and the builder always resumes its in-progress task first.

**Why:** 10-29 c191649: livv (E223 s2, p0) was blocked behind 19ec only for ordering; the job itself needs no builder time.

**How to apply:** at PLAN, if a dep blocker is in_progress only for a job, `bd dep remove <main> <side>`, and append to the side task: "first launch/poll (1-2 calls), then the rest of the step on <main>; leave this in_progress". Extend the side exp once if its step 1 went to setup (E222 2→3). Even then (c191649→c192040) the builder launched the job and ENDED the step (4 min), livv untouched: "then the rest on <main>" in the side task's notes is not enough. Put "run <main> FIRST; the job = a status check at the END only; no exp step for a status check" in BOTH tasks' notes, and launch the job yourself only if it's a lead-permitted call (it isn't: builder role). 3rd time (c192040→c192547) notes in BOTH tasks were ignored too: the builder resumed in_progress 19ec and only polled. What works: `bd update <side> --status open` + `bd dep add <side> <main>` (side waits on main), then check `bd list -s in_progress` is empty and `bd ready` shows only the main bet. Do this the FIRST time, not notes. Related: [[plan-builder-slot-job-reader-last]], [[plan-builder-left-task-open-blocks-main-bet]].
