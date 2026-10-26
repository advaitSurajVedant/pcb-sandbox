---
name: plan-builder-bg-arms-died-launch-task-ahead-of-read
description: Builder's s1 measuring arms started in-step in the background (.sh with &) died at step end, task left in_progress → lead makes a p0 launch task, reopens the read and makes it depend on the launch
metadata:
  type: feedback
---
When a builder handoff says "launched both arms in the background, read when they end" (E127 s1, 10-26 01:07), check with pgrep and the output dir: the processes are gone at step end and no result JSON exists.

**Why:** in-step background runs always die when the step ends; only tools/gpu-run jobs survive. The builder's spec said "Steps" but never said "as a gpu-run job", so it ran them in-step.

**How to apply:** create "[E<n>] Launch ... as a gpu-run job" p0 with Done when = job id running + appended to the read task + read deferred to job end (ISO UTC). Then `bd dep add <read> <launch>` and `bd update <read> --status open` (an in_progress read would be picked first). No exp step for the launch. In future specs for any run over a few minutes, write "run it as tools/gpu-run job" in Done when. See [[plan-launcher-in-done-when-not-notes]], [[plan-read-ready-at-launch-defer-to-job-end]].
