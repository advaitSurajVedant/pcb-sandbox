---
name: plan-job-out-dir-holds-older-board-runs
description: A job's output dir reused across runs (runs/e143/e148) held a board from an older run (pwm 17:28) the new job never ran; check dir mtimes vs the job's cmd.txt before the read
metadata:
  type: feedback
---
When a job finishes, compare each board dir's mtime in its output dir with the job's runs/jobs/<id>/cmd.txt time
(and the job's out.log board list). E154's job (e154seq-20261026-192104) ran 5 boards, but runs/e143/e148/ also
held pcbench__pwm-2420-lus from an older 17:28 run; a glob-based read script would count it.

**Why:** read scripts glob the dir; an old board's result would enter the GO/stop rule unnoticed.
**How to apply:** in the read task's notes, name the boards the job ran and tell the builder to exclude the rest.
Also: when the job ended before the deferred tasks' date, undefer them (`bd update --defer ""`), launch the next
job first (p0), then the read in the same step. Related: [[plan-job-ended-early-undefer-fold-small-arms]].
