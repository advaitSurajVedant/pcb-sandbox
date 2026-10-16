---
name: review-time-split-change-needs-clean-boards-in-fast-loop
description: A router change that moves time between stages (stop one stage early on a trigger) must have its fast loop route already-clean boards that cross the trigger, not only the targets
metadata:
  type: feedback
---
A "give stage B more time by ending stage A early when open > N" change (fr-keepout-v31, REVIEW c20261015-212514) takes time from boards the champion already makes clean. Check its cause claim in one python call over the stored candidate.log files (fallback.stopped == "time", total_s, batches) and put a clause in the spec: the fast loop routes some currently-clean boards that pass the trigger beside the targets.

**Why:** the gain rule fails on any lost clean board; a target-only fast loop hides that loss until the Referee's screen, which costs a cycle.

**How to apply:** at PLAN, name 2-3 clean boards with open > N at the trigger time (from the stored logs) in the spec's fast loop. Related: [[plan-fast-loop-must-run-registered-command]].
