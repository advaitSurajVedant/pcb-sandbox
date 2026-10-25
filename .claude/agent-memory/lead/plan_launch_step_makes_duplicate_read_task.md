---
name: plan-launch-step-makes-duplicate-read-task
description: After a builder launch step, check bd list for a new ready p0 "poll/read" task it created; it duplicates the lead's deferred read and would burn a builder step polling a 2 h job
metadata:
  type: feedback
---
A builder launch step (E105 pcb-ds2p, 10-25) created its own follow-up "[E105] Poll job, read summary, register or stop" at p0, ready, while the lead's read task (pcb-c2ay) was already deferred to the job's end.

**Why:** a ready p0 task jumps the queue; the next builder step would poll a job that started minutes ago and end with nothing, delaying the other bets.

**How to apply:** at PLAN after a launch, `bd list -s open` for new builder tasks; close the duplicate ("duplicate of <read>"), append the job id to the deferred read with --append-notes, and extend the exp budget by 1 if the read is past it (`lab.py exp budget E<n> --add 1 --why ...`). Related: [[plan-launcher-in-done-when-not-notes]].
