---
name: plan-match-call-unsplit-violations
description: E481 s1 answered "positions match" but left 163 of 182 load violations unnamed; extend diagnose +1 to split per fix item before shaping a version
metadata:
  type: feedback
---
A diagnose that answers its question (E481 s1: Freerouting saw the bus exactly where planned, kept it fixed) can still leave the deciding fact unmeasured (+182 load violations, only 12 hole_to_hole + 6 co-located + 1 crossing named).
**Why:** shaping a fix from 19 of 182 repeats the top-N trap (E460: top 5 held 1240 of 5806 mm).
**How to apply:** extend the diagnose +1 with a per-item table (hit type, board's own clearance), sum checks against both counters (FR violations, DRC shorts), and a pre-written stop rule (hits at hop rows → fix hop spacing; spread on ribbon → move corridor). Chain it behind a directive's promised first step with bd dep rather than jumping it.
Related: [[plan-topn-diag-sum-vs-target-gap]], [[plan-locked-plan-erased-third-time-stage-split]]
