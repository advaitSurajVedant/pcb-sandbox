---
name: review-order-file-worked-and-closed-task-leaves-launch-untasked
description: REVIEW of a step done from a short order file (both parts green); closing the task on success leaves the next launch with no task; a 0 in a check's "sees boards" field may be a subset-only path
metadata:
  type: feedback
---

A short order file named in the task's first line worked (REVIEW c20261014-162257): the Referee did a background
chain + a tested wrapper in 35 of 55 calls, where the long task note had cost a whole failed step the cycle before.

**Why:** the Referee spent 7 calls finding my order in a long bd note and ran out; a 44-line file with parts, waits,
counts and an END witness fixed it.

**How to apply:**
- Keep ordering multi-part Referee steps by a short order file (parts, call cap, exact before/after counts, witness).
- If my order says "close the task when green", the follow-on step (e.g. the launch) has NO task afterwards: say so
  in STATUS Next and the handoff so the next PLAN creates it (do not reopen a closed task for new work).
- Re-run the step's own no-route check at HEAD myself (cheap) and read every field: a field like
  "aa_runs_sees_boards: 0" can be a subset-only path (suite_boards) that full-suite runs never call — grep its
  callers before calling it a launch blocker; record it as a ruling needed before the verdict instead.
- Builder idle hint from token_report (75/82 runs no change) recurs while a release is in flight: flag it for PLAN.
