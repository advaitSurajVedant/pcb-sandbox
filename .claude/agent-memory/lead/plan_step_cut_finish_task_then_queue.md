---
name: plan-step-cut-finish-task-then-queue
description: Builder step cut at turn cap mid-measurement (E213 step 1, 61 turns, A* module + 3 settings x 2 boards in foreground) → finish-and-measure step closes the bead, fix goes in a NEW bead after the side bet
metadata:
  type: feedback
---
When the builder's step is cut at the turn cap with code landed but measurements missing (E213 pcb-sr3e 10-29: 607-line
guided A* + C++ core + 3 settings on 2 boards, runs 50-240 s each in the foreground), do not pile the next fix into the
same bead. Append notes: finish the missing numbers + one loss table that names the failing part, max ~35 calls, every
run in ONE script, then CLOSE. Put the fix in a new bead that depends on the side bet's task, so the queue alternates
main / side / main / infra (bd dep add <new> <side>; move the infra bead to depend on the new one).

**Why:** a still-open multi-step bead blocks every task that depends on it (E212, E210 waited), and a step that builds
plus measures plus tunes overruns 60 turns. The loss table also lets the next PLAN pick the fix from data (lane too weak
vs layer mismatch vs pin ends) instead of guessing.

**How to apply:** read the ops report's "What landed" numbers first; spec counts of tool calls and "no foreground loops";
ask for at least one test that runs under `uv run pytest` without pcbnew. Related: [[plan-builder-left-task-open-blocks-main-bet]].
