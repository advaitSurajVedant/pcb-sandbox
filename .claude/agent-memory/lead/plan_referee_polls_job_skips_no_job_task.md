---
name: plan-referee-polls-job-skips-no-job-task
description: Referee with an in_progress scoring job polls it each step and skips an open no-job task (e14 cut missed 5 steps even with p0 + notes on both tasks) → retitle the in_progress task "FIRST <x>"; its "would disturb the job" worry is void, aa_runs jobs run in a pinned worktree
metadata:
  type: feedback
---
When the Referee holds an in_progress task on a running job, it takes that task each step ("nothing to do, job runs", 5 turns) and never reaches an open task below it, even one that needs no job. Case 2026-10-27: owner wrote e14 into eval/VERSION at 06:34; pcb-ke52 (cut the e14 release) went p0 with notes on it AND on the in_progress pcb-3zp4 (v41 scoring) at 07:28 and 07:40; still 5 Referee steps (065808 … 073601) polled only, no e14 line in eval/RELEASES at 07:43. The Referee reads only titles in 5 turns, not notes.

**Why:** the work protocol starts with "your in-progress task if you have one"; a short polling step never opens `bd show`, so notes are unseen.

**How to apply:** at PLAN, `rg e<N> eval/RELEASES` after an owner release; if missing, RETITLE the in_progress task ("[E..] score vNN - FIRST cut e14 (pcb-xxxx, no job), THEN poll") and set the cut task p0. If the Referee's reason is "don't disturb the running scoring job": check runs/referee/<task>/plan.json `release_commit`/`worktree` — eval/jobs/aa_runs.py checks out the release commit detached in its own worktree, so main-tree eval/ edits can't reach it. Same for the builder: retitle works there too ([[plan-retitle-task-when-notes-change-step]], [[plan-in-progress-read-job-running-reopen-defer]]).
