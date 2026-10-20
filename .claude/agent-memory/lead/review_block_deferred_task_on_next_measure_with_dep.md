---
name: review-block-deferred-task-on-next-measure-with-dep
description: REVIEW, a launching task's job ended but a measuring task must run first: set it open + bd dep on that task instead of undefer-to-in_progress; and how to rule a fix-vs-split ask
metadata:
  type: feedback
---
When a self-deferred launching task's job has ended but another task (e.g. a [measure]) must run first, do NOT undefer it to in_progress (the builder takes in_progress first and skips the other). Instead: `bd dep add <task> <first-task>` + `bd update <task> --status open`, then check `bd ready -l role:builder` shows only the first task. The order then holds with no review in between.

**Why:** REVIEW c20261020-152723-c1, pcb-n67j (job done) vs pcb-rrra (owner's measuring idea); my PLAN handoff said "undefer to in_progress", which would have skipped rrra.

**How to apply:** also for a Referee asking "fix or split" after a narrow, understood check failure (e10 Aleste wildcard names): rule FIX in the smallest form (skip the few items that break) with a hard split in the same step if still red, so one release and one owner bump survive. See [[plan-two-owner-suite-changes-one-release]].
