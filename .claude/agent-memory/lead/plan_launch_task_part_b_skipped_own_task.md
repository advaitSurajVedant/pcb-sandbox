---
name: plan-launch-task-part-b-skipped-own-task
description: A launch task with a light Part B: builder closed it at launch, Part B and its own read-time note wrong (E185 at46) — give the light part its own p0 task
metadata:
  type: feedback
---

A builder task "Part A launch the job, Part B write features.json" was closed right after the launch (E185 pcb-at46, 10-27): Part B undone, no handoff, and the builder made a duplicate READ task, ready now, with the start written in local time as UTC (21:47 local = 04:47Z).

**Why:** the builder treats the launch as the step's end; a ready duplicate read makes it idle-poll the job for hours.

**How to apply:** at the next PLAN after a launch task, check the close note against every "Done when" item; put the light part in its own p0 task; close any new ready READ task that duplicates the deferred one, and re-defer the kept one from the job id's local time + 7 h (PDT) to UTC. Refines [[plan-launch-step-pair-with-light-task]] and [[plan-check-defer-time-utc-vs-local]].
