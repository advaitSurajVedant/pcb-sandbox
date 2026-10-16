---
name: plan-no-answer-dead-background-routes-and-dry-run-of-apply
description: PLAN with no human answer yet, a builder trial whose background routes died with the step, and a Referee step to fill while a patch waits for the yes
metadata:
  type: feedback
---

PLAN c20261013-161258 (pcb-rk3p step 2, pcb-n0h7 step 3). Nothing scored, no answer; two in-progress tasks, no new bead: the orders went as the last note on each task (`bd note <id> --file`), titles updated with `bd update --title`.

- Routes that must outlive nothing: decide foreground or job with numbers, not by habit. Sum the stored wall seconds of the same boards (here result.json wall_s of the preview, one side 1146 s, two sides about 38 min) against the 90-minute step less 15, and against the 10-minute limit of one command.
  **Why:** the builder's 18 routes were started with the Bash background flag and died with the session (0 of 18); tools/gpu-run takes only committed scripts under router/ or eval/, so a job costs two more steps.
  **How to apply:** if a trial script routes every side in one call, order ONE stop rule in it (no route starts after 200 s of a call; with a 360 s cap a call ends within 560 s), the command in the foreground with timeout 600000 ms until "left" is 0, and say in the order: nothing with the background flag, & or nohup. Grant one more step in advance for the case the calls run short, and fix what a missing side means (NOT MEASURED, nothing registered).
- Third time 2026-10-16 (pcb-9tv1 step 1): my spec said "foreground calls under 8 min" and the builder still backgrounded the gate's routes; 5 rows, one step lost. "Under 8 min" reads as a hint, not a ban. At REVIEW: `pgrep -af <script>` (only your own shell = dead) + `wc -l` rows + empty .out.
  **How to apply:** in a spec whose gate needs routes, write "NEVER the Bash background flag: the step ends and the routes die" and give the per-call command (`--boards <id>`, jobs so one call fits 8 min).
- Referee step while a patch waits for the human's yes: one deliverable (the supervisor's ask after a 180-call step) = the dry run of the apply in a detached worktree, test failures classed PIN / WINDOW / REAL, readers of the two version values, the runbook. It answers the Risks item I had left unchecked and fills a control the Referee had named as missing.
  **How to apply:** never order "apply if the yes has arrived by then": an answer is read at a PLAN (see [[plan-human-answers-arrive-one-letter-twice-and-acceptance-side-effects]]). Name the way out if the write guard refuses the human's file inside the worktree.
- Owed items: my REVIEW handoff said "append the rulings to the task"; rg on `bd show` showed they were not there. Put them first in the PLAN's note.
- A reply of mine under a human answer went stale when the question changed (it still named the withdrawn default): correct the reply in place with "CORRECTED <time>" and archive the old line verbatim.
- Write before the data how each word reads for the next ruling (FIXED-COSTS = the pin with thin pieces deleted closes more than the fix version: speaks for the pin).
- Bash refuses a compound with `git apply --check X; echo rc=$?`; run `git apply --check X && echo APPLIES` as its own call.

## Index line as it stood until 2026-10-14 (moved from MEMORY.md)
- [PLAN, no answer: a trial's background routes died with the step; Referee step while a patch waits for the yes](plan_no_answer_dead_background_routes_and_dry_run_of_apply.md) — foreground by stored seconds + stop rule; dry run of the apply, never a conditional apply
