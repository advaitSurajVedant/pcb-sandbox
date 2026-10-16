---
name: review-confirm-yes-repoint-next-window-task-off-side
description: REVIEW when a confirm verdict says yes - swap best/since-gain/next cells, and re-point the queued window task's OFF side from run 1 to all 3 runs with a flipper break rule
metadata:
  type: feedback
---
When a screen pass is confirmed (line_gain yes over 3 runs), the next window task was usually specced earlier against the
screened run only (r1). Re-point it by bead note: OFF side = the 3 stored Referee runs; boards clean 2 of 3 count as
broken only if open in both ON routes AND worse than their worst stored run.
**Why:** c20261016-041406: v30 confirmed at +2, but 3 of pcb-i5ps's must-not-break boards (from r1) flip 2 of 3; a strict
"open in both ON routes = break" would reject a good fix on noise about 1 time in 9 per flipper.
**How to apply:** in the same REVIEW, also grant one more step if a block's budget was lost to a dead background run
(say so in the bead), and recount the measuring share from `git log --format=%s` (builder/referee step subjects).
Related: [[plan-screen-gain-confirm-without-champion-reruns]], [[review-builder-steps-short-one-part-per-step]].
