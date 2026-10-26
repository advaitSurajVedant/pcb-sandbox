---
name: plan-shared-job-needs-job-list-launcher
description: Folding several exps' arms into one gpu-run job fails when they need different board lists (launcher = one arm list x one board list) — spec a --jobs [arm, board] list mode first
metadata:
  type: feedback
---

When several experiments' arms ride in one gpu-run job (one builder job per role), check the launcher can run them:
E143's launcher took one arm list x one board list, but E143 wanted 4 arms x 5 boards, E140 2 arms x 3 boards,
E145 1 arm x 2 boards; also the "mild via" arm my notes asked for did not exist and combo still had a dropped setting.
Three PLANs had appended arms to the launch task's notes without checking (c100337 and before).

**Why:** a job runs one command; mismatched arm/board groups would mean serial jobs (hours lost) or a wrong launch.

**How to apply:** before a shared launch, read the launcher's ARMS dict and argv (2 tool calls). If groups differ,
spec a p0 builder task: job-list mode (`--jobs file.json parallel`, [arm, board] pairs, longest first), missing arms,
a short foreground dry, and the end estimate (sum budgets/parallel + longest + 15 min); launch task depends on it.
Related: [[plan-gpu-run-one-job-per-role-queue]], [[plan-train-code-uncommitted-launch-next-step-budget]].
