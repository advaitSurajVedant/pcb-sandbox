---
name: plan-off-by-default-guard-replay-failing-stage
description: A guard judged inert where the failure was absent (pcb-7ji9 keep_connected on v40) is the fix once a change creates the failure (E291 lanes: dangling.clean opens 4->40); spec a snapshot replay of the failing stage, not a full rerun
metadata:
  type: feedback
---
When a stop line fails at a late pipeline stage, check whether an off-by-default guard for that stage already exists,
and spec a replay of only that stage on the saved snapshot before the stage (PCB_STAGES=1), in the same builder step.

**Why:** E291 s3: the lane lock held to stage 08 (1372 of 1532 mm), then stage 09 dangling.clean deleted 1128 mm and
raised opens 4 -> 40. Its keep_connected guard (pcb-7ji9, 10-22) was closed as "fixes nothing" because on v40 boards the
opens came from upstream; with lanes the cleanup itself opens them. A full srambo rerun is 742 s (> 10 min foreground,
and gpu-run needs committed code = one lost step); replaying stage 09 on the snapshot takes minutes. E293 is the test.

**How to apply:** at a late-stage NO-GO, `rg` the stage's module for opt-in flags and `bd search` its old tasks; part C
of the spec = replay on the snapshot, foreground, informational, same stop line; the full-run launcher is written in the
same step for the next one. Related: [[plan-fixed-copper-stripped-by-own-legalize]].
