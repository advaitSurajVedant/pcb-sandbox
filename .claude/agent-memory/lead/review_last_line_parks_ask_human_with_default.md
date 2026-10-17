---
name: review-last-line-parks-ask-human-with-default
description: REVIEW where a park leaves one open line whose gate is predictable from the builder's informational rows: write the [human] question now, with a default option, so no cycle idles
metadata:
  type: feedback
---

When a REVIEW parks a line and the only other open line's gate (park unless a version registers) is already
predictable from the builder's informational rows of a live fast loop, write the single [human] question at this
REVIEW (plain words, options a/b, my pick, "if you don't answer, I follow (b)"), with (b) inside program.md's list
(placement new target group + data work), and add a bead note to the gate task telling the builder how to close.

**Why:** c20261016-210220: the grouping model parked (pcb-15lw early park), placement's js-v7 rows showed 0 of 3
targets clean, the router line was parked by the human's 16:46 message; the biggest failure group (large boards)
is router-side, against the human's direction, so it needs their word. Asking one cycle earlier saves a cycle.

**How to apply:** ledger: shrink rows by swapping cells to "Old cell: `git show <HEAD>:comms/plans/methods.md`";
edit via a script under runs/lead/ (no $VAR in Bash). PLAN then follows (b) until the human answers; the
"WAITING FOR OWNER" line only if no work exists. Related: [[plan-human-redirect-start-queued-line-park-active]].
