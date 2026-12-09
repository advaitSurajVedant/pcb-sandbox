---
name: plan-closed-item-scope-check
description: A "closed" line in STATUS can be narrower than it reads (E579 "fanout end to end" covered only near-clean layouts, not bobc/120-ch) - check the job's board list before reusing or refusing the lever
metadata:
  type: project
---
"Closed: fanout end to end E579" covered only the near-clean layouts of job e579-20261208-102434 (Flash, iCE40...); `rg bobc|120-channel` in its out.log found nothing. E606 (12-09) then showed via-cause opens are 46 of 59 on bobc and 120-ch own layouts, so the lever was still open there.
**Why:** closed-list lines are one-word summaries; reopening or refusing a lever on them misreads scope.
**How to apply:** before adding rows to a "closed" lever, grep the closing job's log for the target boards; reword the closed line with its scope. Extra rows get a VOID band vs stored count and a margin set before the run.
