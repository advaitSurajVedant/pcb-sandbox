---
name: plan-driver-wait-idles-inprogress-builder-and-base-on-pending-verdict
description: PLAN check - tools/cycle.py job-wait ignores in_progress beads, so a builder bead carried across steps idles the builder during every Referee job; and how to base a fix when the base version's verdict lands after the builder's step
metadata:
  type: project
---
The driver's job-wait (tools/cycle.py nothing_ready) counts only `bd ready`; a claimed in_progress bead is not
ready. A builder bead carried over steps (the normal multi-step protocol) therefore idles the builder for the whole
Referee job (131 min on 2026-10-16 with pcb-i5ps step 2 pending; 947 min of job-waits 10-15..10-16).
**Why:** my own 2026-10-08 rule ("claimed in_progress beads don't count") was meant for the referee's poll-only beads.
**How to apply:** at PLAN, `git log --format=%s | rg job-wait` for waits; RFC filed 2026-10-16
(driver-wait-counts-builder-in-progress, task pcb-rqwm, option A = 2 lines). Interim B, disclosed to the human:
the builder ends an unfinished step with `bd update <id> --status open`. Check at REVIEW that it did; drop B once the
human answers. 2026-10-16 c095139: the builder did NOT (pcb-k29a left in_progress, B lived only in STATUS Next);
I reopened it at REVIEW and put the B line into the bead's notes: a multi-step bead must carry B itself.
B's cost: c101116 the driver started a builder step on the open bead while its own job ran; it read only its
handoff, polled in 3 turns and skipped the side work my PLAN note (bead notes tail) asked for. The step still counts
toward the line's window. Put a waiting step's side work in the handoff-visible place (bead DESCRIPTION top line).
RESOLVED 2026-10-16 10:35: the human applied A (commit 5538905d, tools/cycle.py); interim B is over, told in the
k29a/nbpp notes at PLAN c103544. Beads stay in_progress between steps. Verify once: no job-wait with one started.
Same session: the human answered BOTH (a) and (b) to a two-option [human] question; act on the applied one (the tool
change) and say the other is needed only if it fails. A tool change the human applies shows up as a
"request accepted (change applied by Claude)" commit: `git show --stat` it at PLAN start, it can undefer a task.

Base rule when the base version's verdict comes AFTER the builder's step in the same cycle (builder runs before the
Referee): base the fix on the likely best (screen PASS, lost 0, confirm runs stored) with its stored Referee runs as
the OFF side, and pre-create the screen task with "bar = the line's best at launch" so a NO only needs a re-rule.
A base on the older best would fail the newer best's bar by construction (v30-based v35 vs v34's +4 boards).
Related: [[plan_conditional_screen_task_for_maybe_registered_version]].
