---
name: plan-rerun-same-dir-stale-run-json
description: A rerun into the same output dir leaves the dead run's run.json in place (E313 L 01:07 vs rerun 07:05); read specs must name the mtime to trust
metadata:
  type: feedback
---
When a job arm is rerun into the same folder, the dead run's run.json stays until the new one overwrites it at the end
(E313 arm L, 11-03: run.json dated 01:07 = the run that died at 300 s; rerun started 07:05). A read task that says
"start when run.json exists" would read the dead run.

**Why:** read beads gate on file presence; the stale file passes that gate.
**How to apply:** at PLAN, ls -la the arm folder of any rerun; in the read spec write "run.json newer than <launch time>".
Related: [[plan-count-rows-before-trusting-job-eta]].
