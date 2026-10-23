---
name: plan-last-step-defer-gated-ready-task
description: PLAN of a line's last step → check bd ready for a gated task (starts at a milestone not met) with no blocker; the builder claims it when the active task closes, so defer it
metadata:
  type: feedback
---
When specing a line's last protected step, run `bd ready -l role:builder`: a task gated only in words ("starts at
M1") but with no dep is ready, and the builder claims it as soon as the in-progress task closes. Defer it
(`bd update <id> --status deferred --append-notes "<why, what starts it>"`) so the REVIEW, not the queue, picks
what follows the park.

**Why:** bcvs step 12 (PLAN c20261023-081143-c1): pcb-31sp (search-net, "starts at M1", M1 missed) sat ready;
after step 12 it would have started the owner's option (c) by default instead of the written default (a).

**How to apply:** at any PLAN where the active task may close this step, list ready builder tasks and defer or
dep-block every one the plan does not want next. Related: [[review-milestone-chain-unreachable-ask-owner-before-park]].
