---
name: plan-milestone-metric-needs-router-summary-line-and-read-kit
description: PLAN rule when a lead-defined milestone metric (e.g. the core's coverage share) must be read by the Referee - spec a router-printed summary line and a frozen read-kit prep step
metadata:
  type: feedback
---

A milestone number the lead defined (bundle core M1: core-made / found ribbon connections >= 0.8) is not in any scorer row.
Spec it in BOTH beads in the same PLAN: the builder's router prints one fixed-format line per board
(`BUNDLE_CORE_SUMMARY {json}` in candidate.log) before registering the version; the Referee's scoring task gets a
PART 0 prep step (frozen read kit: M1 line, share sum from candidate.log, M2 table vs the champion's stored runs,
self-tests on stored rows) in its first idle step, so the screen's launch is constants only.

**Why:** without it the screen would read clean boards only and the coverage reading could not be checked, or the
Referee would spend a launch step writing a reader (pcb-bcvs / pcb-yca1, 2026-10-23).

**How to apply:** any new line whose milestone uses a router-internal count. Prep counts as measuring (cap 4 of 20).
Related: [[plan-screen-as-three-run-job-with-stop-rule]], [[review-milestone-trivially-met-by-fallback-add-coverage-share]].
