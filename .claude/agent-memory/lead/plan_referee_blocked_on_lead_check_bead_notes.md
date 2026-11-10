---
name: plan-referee-blocked-on-lead-check-bead-notes
description: STATUS said "Referee scoring v66" for 30 h while its bead notes said "waiting on lead ruling" a dozen times (gate failed, commit ''); read the in-progress referee bead's notes every PLAN
metadata:
  type: feedback
---
Every PLAN, read the notes of the Referee's in-progress bead (`bd show <id>`), not just the brief's "FOR THE REFEREE" list.
**Why:** 11-09 00:20 to 11-10 09:00 the Referee posted "NOT started, needs lead: stop E429 or order a relaunch; v66/v67/block-one-layer-v1 have commit ''" over 12 times; I kept writing "the Referee is the slow part". A gate bead closed as "superseded" (pcb-54nzd) also left E413's gate unread. Same day, v65's score was void because its worktree lacked a data file (commit '' class).
**How to apply:** when a scoring bead depends on a builder gate, rule on the gate in the same PLAN it closes (stop or score); when a version record has commit '', write the commit sha + "check every env path exists in the worktree" into the referee bead. See [[plan-launch-bead-slot-check-first]].
