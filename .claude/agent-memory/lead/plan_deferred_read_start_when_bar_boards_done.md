---
name: plan-deferred-read-start-when-bar-boards-done
description: A read deferred to a job's end can start early when the boards its pre-ruled bar needs are done — check per-board output mtimes against the job list (E161 17 of 18 done 1 h early)
metadata:
  type: feedback
---
Before leaving a builder idle until a job ends, list the job's (arm, board) pairs (jobs.json) against each board dir's log.json/newest-file mtime. If every board the read's GO bar names is done, undefer the read now (p0) and keep only the launch that needs the job slot deferred.

**Why:** E161 (10-27): the read was deferred to 10:40Z for Aleste's 2.7 h, but at 09:32Z 17 of 18 runs were done and the bar needed only PSLab/120-channel + their controls; the builder would have idled a cycle.

**How to apply:** in the read's notes, tell the builder to check mtimes after job start (dry-run leftovers in reused dirs, see [[plan-job-out-dir-holds-older-board-runs]]) and to write "control pending" for the unfinished board.
