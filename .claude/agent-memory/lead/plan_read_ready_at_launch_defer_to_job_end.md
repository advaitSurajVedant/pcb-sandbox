---
name: plan-read-ready-at-launch-defer-to-job-end
description: When the Referee closes a launch task, its builder read task becomes ready at once while the job still runs; defer the read to the job's estimated end so the other bet's step goes first
metadata:
  type: feedback
---
A read task blocked-by a Referee launch task wakes the moment the launch closes, though the job runs for ~25 min.
A builder claiming it then burns a step on "still running, no step".

**Why:** E121 (10-25): lk3a closed at 20:47, 90ii (p0) ready at once; E122's iap4 (p1) would have been skipped.

**How to apply:** at PLAN, if a launch just closed, estimate the job length from a like job's runs/jobs/<id>/
mtimes (cmd.txt → exit_code; E096 arms 0,3 on 120-channel = 23 min), `bd update <read> --defer <ISO UTC>` a few
minutes past it, put the job id in the read's description (runs/lead script, --body-file). Then the other bet's
ready task is the builder's next step. Related: [[plan-bd-defer-minutes-and-accept-tool-version-slip]].
