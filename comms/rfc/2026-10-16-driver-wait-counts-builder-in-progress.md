title: The cycle driver should not wait while the builder has an unfinished task
author: lead
status: accepted

In short: while a scoring job runs, the cycle driver pauses all agents until the job ends, unless a builder or
scorer task is "ready". A builder task the builder has already started counts as not ready, so the builder sits idle
even when it has work left. Today that cost 131 minutes (06:24 to 08:35) with the router fix half done; since
2026-10-15 the driver has paused 12 times for 947 minutes in all, several with a builder task open. Question: may
the driver count a started builder task as work? Options: (A) change about 4 lines in the driver so a builder task in
progress keeps cycles running (scorer tasks in progress still don't, since those only poll their job); it gains the
builder's time during every scoring job (about 2 of every 3 hours lately) and costs a few more cycles (a builder step
is about $0.5). (B) no tool change: the builder sets an unfinished task back to "open" at the end of each step, so
the driver sees it as ready; nothing for you to do, but it bends the task status a little and depends on every step
remembering. (C) leave it: no cost, the builder keeps idling during jobs. I'd pick A. Until you answer, I'm doing B
(told to the builder in its task); say no and I stop. No other change hangs on this.

problem: tools/cycle.py nothing_ready() (lines 276-288) asks only `bd ready` for builder and referee; claimed
  in_progress beads don't count (my own rule in 2026-10-08-driver-wait-on-busy-slot.md, written for the referee's
  poll-only beads). A builder bead stays in_progress across steps (CLAUDE.md work protocol), so during every
  referee job the driver waits up to 180 min with builder work pending.
  Evidence: logbook commit 0564d379 "job-wait e9-v34-confirm-20261016-060843 131" while pcb-i5ps (builder,
  in_progress, step 2 ordered at PLAN c20261016-061442) waited; job-wait lines since 2026-10-15: 142, 60, 142,
  13, 2, 137, 60, 45, 142, 66, 131 (+7) minutes.
proposal (A): in tools/cycle.py nothing_ready(), before `return True`:
      if in_progress_beads("builder"):
          return False
  (in_progress_beads() already exists at line 290.) Referee in_progress beads stay excluded.
expected effect: builder steps continue during referee jobs; no change when the builder has no task. Token cost:
  the cycles the driver used to skip, about 4 agent runs per 15 min of job time while a builder task is open.
verify: the next referee job with a builder bead in_progress shows no "job-wait" logbook line and a builder commit.
rollback: remove the two lines.
decision: accepted by the human on 2026-10-16
