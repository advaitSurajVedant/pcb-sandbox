---
name: plan-cap-lift-fails-free-class-diagnose-search-mismatch
description: When lifting a stage limit gains on one board only but the autopsy still calls many opens "free", diagnose the autopsy path test vs the router's own search per open before more time or tries
metadata:
  type: project
---
E187 (10-28): lifting the fallback A* 60-try cap closed 5 on 120-channel, 0 on PSLab (0/8) and 0 on Aleste (0/8, 58 stays 58) though the autopsy calls 22 Aleste opens free (short, median 6.4 mm; ExG 2.5 mm). Stopped; opened diagnose E188 (budget 1): per free open, tried? deleted later (E146: legalize deleted ExG's free ones)? fallback alone found? first differing param (grid/clearance/width/pad exit); pre-ruled one part ≥20/38 → fix exp.

**Why:** "free" means the autopsy's 0.2 mm path test passes, not that the router's search can; more time/tries cannot help where the search itself differs.
**How to apply:** when a time/cap lever fails on free-class boards, measure the autopsy-vs-search mismatch per open first ([[plan-cap-hit-all-success-not-more-reachable]]); autopsy rows are in `list` with key `class`, routed board path in `routed`.
