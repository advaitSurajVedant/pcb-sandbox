---
name: plan-join-spec-simplified-check-impl-before-stop
description: Before applying a stop line, check the change was built whole (builder simplification E257 s2, or my own spec naming only one of two places the cause sits, E279 s1); half-built = continue, same line
metadata:
  type: feedback
---
E257 step 2 (10-30): spec said "searched join ≤3 mm, else splice into own copper"; builder built straight/dogleg joins on one layer only. 1103 of 1137 tries rejected "no own copper within 3 mm"; kept 1319→1321 vs bar 1719. My prior PLAN rule said "below → stop", but the failing part was a simplification, not the idea.

E279 step 1 (10-31): my spec staggered only the START stand-ins; the cause (packed column 0.46 mm from the lane wire) sat at both ends. Starts 12/50 open (9 rank 0), far ends 50/50 open → 62 > stop line 20. Continued with s2 = far end mirrored + rank-0 offset, same stop line.

**Why:** stopping would close an idea on a part never built; the half that was built showed the effect (starts 50→12 open).
**How to apply:** at a NO-GO, read the step's method line (s*.md) against the change text and against every place the cause occurs (both ends, both layers, every rank); if a part is missing, spend the next step on it with the same bar, and say so in STATUS. When writing a change, list each place the cause sits. Related: [[plan-bar-halves-skipped-measure-first]], [[plan-test-never-ran-plumbing-extend-bisect]].
