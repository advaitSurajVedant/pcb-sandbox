---
name: plan-retitle-task-when-notes-change-step
description: Builder skipped a task twice because its title still said the old step (launch via gpu-run) while appended notes changed it to a foreground replay; retitle + p0. Also: sparse-label pilot fail → change the label, not the pool size.
metadata:
  type: feedback
---

When a later PLAN changes what a builder task's next step is (E156 pcb-x9s0: "code + dry via gpu-run" → "foreground replay on saved snapshots, no job"), appending a note is not enough: the builder read the title, saw "job slot held", and skipped it two cycles running (did the p2 task instead). Retitle the task to the step it now is ("... now, in the foreground (no job, no launch)") and raise it to p0.

**Why:** builders pick from `bd ready` titles and the first notes; the newest lead note sits at the bottom of a long notes block.

**How to apply:** each PLAN, if a builder handoff says "X waits for the job slot" about a task you had re-specced as no-job work, retitle it (`bd update --title`) and set p0, with an append note naming the skip.

Related, same PLAN (E164 → E165): a learn pilot whose pre-set gate fails because the label is sparse (blame read off leftover opens: 0 for 860 of 944 nets on small boards) is stopped as pre-set; the follow-up changes the label to one every item has (detour each planned net forces), not just a bigger pool — see [[plan-preset-unit-holds-side-finding-names-next-label]].
