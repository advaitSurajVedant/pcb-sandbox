---
name: plan-long-two-run-job-gate-run1
description: When a 2-arm x 2-run job is long (E575 step 2 ~13.4 h), launch run 1 only with a pre-registered net-gain gate; per-board loss clause checked over both runs
metadata:
  type: feedback
---
A GO rule "X in both runs" lets run 1 decide alone when it fails: launch run 1, run 2 only if run 1 passes (E575: ~6.7 h instead of 13.4 h).
**Why:** a "loses no board" clause on one run trips on single-run noise (small-board band 0-3), so keep it over both runs; run-1 gate = net clean gain only.
**How to apply:** at launch-bead time for any multi-run comparison, split runs and gate; also check the builder's "cap" suspicion against eval/budget.py first (E575: 300 s was only the e12 pin, e14 = 6 s/conn). See [[plan-single-run-spread-is-noise]].
