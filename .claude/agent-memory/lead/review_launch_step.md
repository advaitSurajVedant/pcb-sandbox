---
name: review-launch-step
description: REVIEW of a cycle whose only step was a job launch with a one-board check; and a file's coverage is its first data line
metadata:
  type: feedback
---

Before a bead note or STATUS line says "file X covers run Y", read X's first data line in the same step.

**Why:** At PLAN c20261010-144258 I wrote into pcb-npg that runs/state/load.tsv "covers aa3 and the end of aa2" from the
human's "since pcb 7.7" and the kit commit time (13:01). Its first line was 13:06:53 (per-CPU columns '-'; values from
13:17:53) and aa2 had ended 13:02:21. The REVIEW had to correct the bead with a second note.

**How to apply:**
- Coverage claims: `rg -n "^<date>T1[234]:" runs/state/load.tsv | cut -c1-170` first, then write the window.
- REVIEW of a launch step: playbook review-nothing-scored (at its 80-line lint cap on 2026-10-10: a new bullet
  needs a split first, so these facts live here). The check's row: runs/eval/<run id>/<suite>/results.jsonl, tier
  values under `.tiers` (`T0_integrity_ok`, `T1_shorts`, `T2_legal_completion`, `T3_drc_errors`, `evaluator`);
  eval_commit, router_pin and modules_in_worktree are in the Referee's record file, not in the row; the plan's
  job1.json has router_commit and CPUs; `git -C <worktree> rev-parse --short HEAD` = eval commit. About 20 tool
  calls; no row of the live job is opened.
- A finished A/A job's times, rc and load per run: one jq of runs/referee/<dir>/job1-record.json (no row read).
- The one-board check on a board that is complete at state 0 exercises no move: say so under Risks.
- Splitting a STATUS Now line in two adds a line: `wc -l STATUS.md` after (57 of 60 on 2026-10-10).

Related: [[plan-at-job-exit]], [[review-two-measurement-steps]]
