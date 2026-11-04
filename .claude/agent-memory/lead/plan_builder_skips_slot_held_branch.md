---
name: plan-builder-skips-slot-held-branch
description: Builder skipped a job-independent read twice in 2 turns (11-03 22:57 and 23:01, E328) even with a DO NOT SKIP note; the fix that works is the bead set in_progress with a title that says it needs no job
metadata:
  type: feedback
---
A builder bead whose fallback branch said "if job X is still running, write the read script on the finished runs" was skipped twice. Both times the builder said "nothing ready" in 2 turns (11-03 22:57 and 23:01, pcb-6uuwy, E328), although 40 of 42 runs were on disk. The second time the bead already had a "DO NOT SKIP" note with the run counts. The builder's own brief says a running job ends a step only when every remaining part needs its output, and it still skipped.

**Why:** in 2 turns the builder sees only `bd ready` titles and `gpu-run --status`. It never opens the notes, so a title like "...when job X has ended" or "read the job" reads as blocked. A wasted builder step costs a full cycle while jobs run for hours.

**How to apply:** at PLAN, count finished runs on disk (`find <out> -name log.json -size +0`). Then `bd update <id> --status in_progress` (the builder continues an in-progress task first and reads `bd show` in full). Put "(this needs no job)" in the TITLE and never name the running job in it. Notes give the order: launch prep first, then the read, with unfinished rows marked pending. Related: [[plan-long-learn-job-holds-builder-slot]], [[plan_launcher_in_scripts_refused_one_job_per_role]] (11-03 repeat: I copied a builder's scripts/ launch line into a bead again; check every launch line against gpu-run lines 133-140).
