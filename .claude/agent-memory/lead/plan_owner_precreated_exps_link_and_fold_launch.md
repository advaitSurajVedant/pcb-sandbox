---
name: plan-owner-precreated-exps-link-and-fold-launch
description: Owner's release (pcb 8.5, D014) came with experiments E209-E211 and builder tasks already made; link them, don't duplicate; fold a deferred launch into the in-progress main-bet task
metadata:
  type: feedback
---
When a new owner directive arrives with experiments and builder tasks already created by the owner (D014: E209 core,
E210 speed, E211 diagnose; tasks pcb-fm5p p0, pcb-w7jo, pcb-264u), answer it with `directive read --exp <main>` and
append lead notes to the owner's tasks; do not create new experiments or tasks for the same idea.

**Why:** the owner's plan is the spec; duplicates would split builder steps and hit the 3-experiment cap.

**How to apply:** the builder keeps an in-progress task across steps, so a deferred launch-only task (E207 pcb-mkvz)
would wait behind a 2-step main-bet task. Put "at step start, if <launch task> is ready, launch it first, then go on"
in the main-bet task's notes. Also: `directive read` on an active directive needs both --reading and --plan; print the
old reading from lab/directives/D<n>*.json and pass it back unchanged when only the plan moves (D006/D009 → E211).
Related: [[plan-launch-step-pair-with-light-task]]
