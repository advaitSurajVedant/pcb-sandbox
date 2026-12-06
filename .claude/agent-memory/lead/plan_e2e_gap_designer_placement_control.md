---
name: plan-e2e-gap-designer-placement-control
description: When end-to-end boards stay unclean under old and new router alike, compare with the same router on the designer's placement before another routing idea (E580)
metadata:
  type: project
---
After E575 (v74 inside the pipeline: 21 v 19 of 35), 10 of 14 unclean boards had the same opens under v40 and v74. Boards also in the router set pointed at placement (E580 decides): same v74, same `detail.required` and budget, designer placement ExG 8 v ours 28, 120-channel 11 v 30. → E580 diagnose (designer placement on all 14, twice, serial; CALL PLACEMENT/ROUTER/MIXED).

**Why:** routing levers were all closed and two slots sat empty for a day; the placed-board pool (193 opens) was larger than the router set's and had never been compared with a known good layout. Own-layout pick (E574/E292) is a different, closed question.

**How to apply:** main slot empty + end-to-end rows flat across routers → check like-for-like fields (required, budget) on boards shared with the router suite, then a designer-placement control. Inline python heredocs with braces and quotes, or very long ones, are refused by the shell: write the script to runs/lead/ first. See [[plan-router-gains-not-in-end-to-end]].
