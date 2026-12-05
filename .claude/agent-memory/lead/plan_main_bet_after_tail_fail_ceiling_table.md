---
name: plan-main-bet-after-tail-fail-ceiling-table
description: Main slot empty after E566 and the fallback was a dup; picked an offline ceiling table over all stored e14 runs before adding a third pick arm (E572)
metadata:
  type: project
---
When every local fix is closed and the only recent gain is a post-routing pick (v73), the next main bet is a per-board ceiling table over stored Referee runs of every version under the same evaluator (E572, 12-04), with branches EVER-CLEAN / LOWER / FLAT fixed before step 1.

**Why:** offline, new by `exp similar`, and it fills the slot while a scoring job holds the machine. Advisor's tightenings: same evaluator + set only, `unconnected_legal` with 0 shorts, a minimum counts only if seen in 2 runs or below the noise band, threshold higher if arms slow each other (E567 LOAD).

**How to apply:** FLAT -> stop and RFC a fresh-board measure (a new scored set is an evaluator release). Go -> `exp similar` on the named setting before the build bead. See [[plan-diag-calls-lead-to-closed-work]], [[plan-predictor-failed-try-post-hoc-pick]].
