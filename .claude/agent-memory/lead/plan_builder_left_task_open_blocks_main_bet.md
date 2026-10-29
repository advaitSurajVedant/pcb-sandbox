---
name: plan-builder-left-task-open-blocks-main-bet
description: Builder left a part-done task in_progress despite "CLOSE at end" (pcb-264u, E210 10-29); its in-progress task outranks bd ready and its bd deps blocked the main bet's task
metadata:
  type: feedback
---
A builder task spec said "CLOSE this task at the end of the step either way", but the builder finished part 1 and left it in_progress (pcb-264u, E210 profile, 2026-10-29). A builder starts from its in-progress task before bd ready, and the main-bet task (pcb-qcgl) depended on it, so bd ready showed nothing and the next step would have been E210 part 2 again.

**Why:** the main bet must get every other builder step; a dependent chain plus a left-open task silently reorders the queue.

**How to apply:** each PLAN, `bd list -s in_progress -l role:builder` and `bd ready -l role:builder`. If a finished-part task is still in progress, the lead closes it with the outcome (bd close -r), opens a follow-on for what is left, and chains it with `bd dep add <new> <task it waits on>` (see [[plan-bd-create-deps-blocks-reversed]]). Then confirm bd ready shows the main-bet task.
