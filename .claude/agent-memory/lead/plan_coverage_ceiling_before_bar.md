---
name: plan-coverage-ceiling-before-bar
description: A method that gains only on the items it covers (E258 stand-ins 165->214 mm on 5 bundles) can't pass a whole-board bar if covered designer mm is small (~420/2518) — compute the coverage ceiling first; v40 noise ~120 mm/board
metadata:
  type: feedback
---
Before setting a whole-board bar for a method that acts only on some bundles, compute its ceiling: designer mm in the covered bundles minus what the control already keeps there. E258 (wide stand-in per bundle in Freerouting) beat v40 on covered bundles (s3 284->409 of 422; s4 165->214) but covered ~420 of 2518 designer mm, so max gain ~250 < the +400 bar; 4 steps spent before the stop rule hit (s4 1441->1198, srambo's 3rd stand-in 5 opens).

**Why:** the bar was set on the total while coverage was the binding limit; also v40 on srambo read 473 vs 593 mm in two seed-0 runs, so a +150 bar is near noise.

**How to apply:** step 1 of a coverage-limited core exp = static coverage table (designer mm reachable) with a stop line (E261: < 40% → stop) before any routing; GO bars on a second seed vs same-seed control. Related: [[plan-stop-line-check-per-bundle-on-changed-bundles]].
