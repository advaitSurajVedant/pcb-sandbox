---
name: review-recount-measuring-share-from-commits
description: STATUS measuring-share line drifts when carried as "N of 20 plus 1"; recount from the last 20 builder/Referee commits, idle waits are not measuring
metadata:
  type: feedback
---
Recount the measuring share (program.md cap: 1 step in 5 of the last 20 builder + Referee steps) from git, not by
adding to the last STATUS number: `git log --format='%h %cs %s' | rg '\]\[(builder|referee)\]' | head -20`, count
only steps that did measuring or scorer work; idle Referee waits ("I did nothing") are not measuring.

**Why:** REVIEW c20261021-151440-c1: STATUS carried "5 of 20 plus 1" (above the cap of 4, which would have forced
cutting measuring tasks); the recount was 3 of 20, because old measuring steps had slid out of the window.

**How to apply:** every REVIEW that touches the Now measuring line; one call, read the 20 subjects.
Above the cap with a Referee measuring task in_progress (it would keep working each step): defer it with a bead note
naming the undefer condition (share 4 of 20 or less) and what goes first (the owner-set release bar); idle waits then
let the share fall. REVIEW c20261021-160345-c1: 5 of 20, pcb-nc4l deferred, pcb-u6kj first.
"At most 1 in 5" = 4 of 20 is ALLOWED; only a 5th waits. REVIEW c20261021-205737-c1: my earlier STATUS line made the
e11 bump request wait for an old step to drop out at 4 of 20, which would have cost cycles; recount gave 3, bump = 4.
Window = EVERY builder/Referee commit in the last 20, idle, no-score and outage-error ones included (they push old
measuring steps out; only measuring steps are counted as measuring). REVIEW c20261022-010044-c1: I first skipped idle
steps and got 80502bc7 16th (5 more steps); the right count was 20th (drops out next step).
"Leaves after N more steps" counts THIS cycle's builder step: the cycle order is PLAN, builder, Referee, REVIEW, so the
Referee step that is the Nth step can itself be the measure (the old one leaves as it joins). PLAN c20261022-082316-c1:
the REVIEW's "after 2 more steps" let pcb-932l STEP 1 run that same cycle instead of the next (set it in_progress, P1,
note the arithmetic, so claim does not pick an older same-priority task first).
