---
name: review-time-split-change-needs-clean-boards-in-fast-loop
description: A router change that moves time between stages (early stop on a trigger, or a new stage after routing) must have its fast loop route already-clean boards that finish near the budget, not only the targets
metadata:
  type: feedback
---
A "give stage B more time by ending stage A early when open > N" change (fr-keepout-v31, REVIEW c20261015-212514) takes time from boards the champion already makes clean. Check its cause claim in one python call over the stored candidate.log files (fallback.stopped == "time", total_s, batches) and put a clause in the spec: the fast loop routes some currently-clean boards that pass the trigger beside the targets.

**Why:** the gain rule fails on any lost clean board; a target-only fast loop hides that loss until the Referee's screen, which costs a cycle.

Second case (REVIEW c20261022-102712-c1): fr-keepout v39/v40 added a pour + retry after routing; they cleaned mppt-2420 but lost Horticulture (clean in all 3 v37 runs), and v42's cleanup guard never fired: Horticulture ran 532/565 s vs the 560 s check with 0 cleanup rounds, so the loss was time. Line parked; 2 builder steps (pcb-7ji9) went to the wrong cause (dangling cleanup) because no one compared runtime_s first.

**How to apply:** at PLAN, name 2-3 clean boards with open > N at the trigger time (from the stored logs) in the spec's fast loop; for an added post-routing stage, read the stored runtime_s of every board clean in all champion runs and list those within 15% of the budget as must-stay-clean controls. Related: [[plan-fast-loop-must-run-registered-command]].
