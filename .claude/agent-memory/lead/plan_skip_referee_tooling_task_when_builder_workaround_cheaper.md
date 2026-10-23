---
name: plan-skip-referee-tooling-task-when-builder-workaround-cheaper
description: PLAN rule — don't create an eval/ tooling task for an idle Referee when the builder's workaround costs one cheap step and the measuring cap's last slot is needed for a deciding read
metadata:
  type: feedback
---
Skip a Referee convenience task (e.g. letting eval/jobs/aa_runs.py take builder board subsets on rs2 suites) when the
builder's workaround is one code step (~$0.4) and a Referee step costs ~$1.4, and the measuring cap (1 in 5 of the last
20 builder/Referee steps) has just one slot left that a pending deciding read (a re-bar or confirm word) needs.

**Why:** PLAN c20261022-182408-c1: the review suggested such a task; Referee eval/ work may count as scorer work under
program.md's cap, so it could push the re-bar read (which decides the champion and the next screen's bar) above the cap.

**How to apply:** reconsider only when builder fast loops recur often (2+ per day) AND the share is at 2 of 20 or lower.
See [[plan-builder-fast-loop-via-aa-runs-plan]].
