---
name: review-undefer-needs-in-progress-and-held-request
description: REVIEW c20261015-042205 - an undeferred bead left open+assigned is skipped by `bd ready --claim` (builder step lost); a release request filed before its green test run is held by setting "status: held"
metadata:
  type: feedback
---

1. `bd undefer` alone leaves the bead "open" with its old assignee; bd 1.3.1's `bd ready -l role:X --claim --json`
   returned [] for it while plain `bd ready` listed it, so the builder step found no task (pcb-fpxu, c20261015-042205).
   **Why:** I knew the recipe (plan_at_job_exit, plan_repeat_branch_fix_version) but my PLAN skipped its 2nd half.
   **How to apply:** every undefer in a PLAN is `bd undefer <id>` + `bd update <id> --status in_progress` in the same
   call; in REVIEW, a builder/referee "nothing ready" commit means: read its session's two bd calls, fix the status.

2. A role's test run left in the background dies when its step ends (log mtime = step end). A request whose evidence
   line still says FILL is premature: set its header to `status: held (...)`; tools/pcb's REQ_OPEN_RE only lists
   open|proposed|pending|awaiting|new, so the human doesn't see it until the role sets it open with the green log.
   **How to apply:** order long checks in the foreground (under 10 min per call, split by file) or via gpu-run.
   See [[review-acceptance-ran-before-last-code-edit]].
