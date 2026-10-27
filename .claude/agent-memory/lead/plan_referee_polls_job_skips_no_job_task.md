---
name: plan-referee-polls-job-skips-no-job-task
description: Referee with an in_progress scoring job polls it each step and skips an open no-job task (e14 release cut left 3 steps after owner wrote eval/VERSION) → p0 + note on the in_progress task
metadata:
  type: feedback
---
When the Referee holds an in_progress task on a running job, it takes that task each step ("nothing to do, job runs") and never reaches an open task below it, even one that needs no job. Case 2026-10-27: owner wrote e14 into eval/VERSION at 06:34, lead undeferred pcb-ke52 (cut the e14 release) at P1; 3 Referee steps (065808, 071525, 072046) polled pcb-3zp4 (v41 scoring) and eval/RELEASES still ended at e13 at 07:26.

**Why:** the work protocol starts with "your in-progress task if you have one", so a P1 open task behind an in_progress one is invisible.

**How to apply:** at PLAN, `rg e<N> eval/RELEASES` after an owner release; if missing, set the cut task p0 AND append a note on the in_progress task saying "do <task> first, it needs no job". Same for the builder: a light task behind an in_progress job read waits. See [[plan-in-progress-read-job-running-reopen-defer]].
