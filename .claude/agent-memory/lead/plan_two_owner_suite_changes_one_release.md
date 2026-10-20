---
name: plan-two-owner-suite-changes-one-release
description: PLAN when the owner approves two suite changes at once (budget 600 s + wide widths, 2026-10-20) — one release, one re-score, split rule if one part's checks fail
metadata:
  type: feedback
---
Fold two owner-approved suite changes into ONE evaluator release so one champion re-score covers both; add a
split rule in the bead (the slow part not green by step N -> release the simple part alone, the rest as a follow-up).
**Why:** each dev-v2 re-score at 600 s is ~2+ h of Referee jobs and counts as measuring; scores never compare across
releases anyway. A budget change needs no router code: run_suite passes the manifest's budget_s and v34's
Freerouting share is a fraction of it (eval/baselines/freerouting.py plan()).
**How to apply:** the router line's bar = the champion's row under the new release; its clean-board gains are the
release's, not a version's. The builder's fast loop can't use run_suite at the new budget before the release, so it
needs its own --budget-s script (write in step 1, gpu-run launch in step 2). Lift the WAITING line by rewording it,
keeping the owner's answers under it.
