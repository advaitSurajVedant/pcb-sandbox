---
name: plan-conditional-screen-task-for-maybe-registered-version
description: PLAN while the builder may register a version this step - pre-create its Referee screen task with a precondition and bd deps on the build task and the Referee's live-job task
metadata:
  type: feedback
---
When the builder's current step may register a version (e.g. joint-search-v4 from pcb-9tv1), create its Referee screen task in the PLAN, not after: precondition "registry lists it, else close unused", bd dep on the build task AND on the Referee's in-progress job task (one Referee job at a time, CPUs 8-15,24-31). Point to the last screen of that line as the template (its runs/referee/<id>/screen.json, same scripts, same word rule).
Same PLAN: if a screen word is pending and the next step on a pass is a confirm, rule the confirm (exception or not) in the screen bead's notes before the word, so the Referee launches it in the word's step.
Job already ENDED, word unpublished (PLAN c20261016-093253, js4): create the confirm bead with `bd dep add <confirm> <screen>` and a "FAIL -> close not needed" precondition, plus an --append-notes on the in-progress screen bead telling it to claim the confirm in the same step.
Screen that also needs a release the human must bump (pcb-zbd6, v38 under e11, PLAN c20261021-205737): add a dep on the Referee's staging task and a precondition "eval/VERSION reads eN"; name the one board that can carry the gain in the bead.
Closing it unused at REVIEW while its live-job dep is still open: `bd close` refuses ("blocked by"); use `bd close <id> --force -r "not needed: ..."` (pcb-ez6j, REVIEW c20261016-192703).

**Why:** PLAN c20261016-053629 (pcb-0frl, pcb-p9r8 note): otherwise the REVIEW sees "registered", the next PLAN creates the task, and the Referee launches a cycle later.
**How to apply:** check `bd ready -l role:referee` shows nothing new afterwards (the deps hold it). See [[review-order-file-worked-and-closed-task-leaves-launch-untasked]].
