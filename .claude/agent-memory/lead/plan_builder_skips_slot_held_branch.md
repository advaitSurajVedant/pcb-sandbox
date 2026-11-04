---
name: plan-builder-skips-slot-held-branch
description: A bead with an "if the job still runs, write the script on finished runs" branch was skipped by the builder in 2 turns (11-03 22:57, E328 read); count finished runs at PLAN and write DO NOT SKIP with the numbers
metadata:
  type: feedback
---
A builder bead whose fallback branch reads "if job X is still running, write the read script on the finished runs" got skipped: the builder answered "nothing ready" in 2 turns (11-03 22:57, pcb-6uuwy, E328), although 40 of 42 runs were already finished.

**Why:** the builder reads "waits on job X" as a block and does not look at what is on disk. A wasted builder step costs a full cycle while the jobs run for hours.

**How to apply:** at PLAN, count finished runs on disk (`find <out> -name log.json -size +0 -newer <job cmd.txt>`). Put the count in the bead's notes with "DO NOT SKIP" and an explicit order: launch the next job first if the slot is free, then the read on what is finished, with the unfinished rows marked pending. Related: [[plan-long-learn-job-holds-builder-slot]].
