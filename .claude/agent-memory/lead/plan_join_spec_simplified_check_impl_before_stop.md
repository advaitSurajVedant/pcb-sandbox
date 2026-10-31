---
name: plan-join-spec-simplified-check-impl-before-stop
description: Before applying a NO-GO stop rule, check the builder built the part as specced; E257 s2 "searched join" became a straight/dogleg ≤3 mm join, so the idea was untested
metadata:
  type: feedback
---
E257 step 2 (10-30): spec said "searched join ≤3 mm, else splice into own copper"; builder built straight/dogleg joins on one layer only. 1103 of 1137 tries rejected "no own copper within 3 mm"; kept 1319→1321 vs bar 1719. My prior PLAN rule said "below → stop", but the failing part was a simplification, not the idea.

**Why:** stopping would have closed the copy-one-legal-path idea on a part never built; budget had 2 steps left.
**How to apply:** at a NO-GO, read the step's method line (s*.md) against the change text before stopping; if a named component was simplified, spend the next step on that component (here pcb-x7xv: replace the follower, maze_finisher joins, vias allowed) with the same bar. Related: [[plan-bar-halves-skipped-measure-first]].
