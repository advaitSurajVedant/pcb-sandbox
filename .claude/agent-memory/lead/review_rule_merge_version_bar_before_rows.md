---
name: review-rule-merge-version-bar-before-rows
description: REVIEW when a merge version's screen is queued behind a pending confirm of one of its parents — rule which bar decides before any row
metadata:
  type: feedback
---
When a version's screen waits behind another version's confirm job (v34 = v30 + v31 waited on v30's 2 more runs,
REVIEW c20261016-011333), the Referee prepares both bar configs and asks which decides. Rule it in the REVIEW,
before any row: the line's best at the time of the word (the confirmed version if its verdict says line_gain yes,
else the old best); the other bar runs beside, informational. Put it in the screen bead with `bd update --append-notes`.

**Why:** program.md screens against "the line's best"; that changes when the confirm lands, and a bar picked after
the rows are read is a choice made on the data.
**How to apply:** check the Referee handoff for "the lead's ruling names which bar decides"; also a Risk line in
STATUS (the higher bar if the parent confirms). Related: [[plan_screen_gain_confirm_without_champion_reruns]].
