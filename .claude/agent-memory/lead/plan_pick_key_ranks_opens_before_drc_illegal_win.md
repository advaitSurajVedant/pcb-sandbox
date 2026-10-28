---
name: plan-pick-key-ranks-opens-before-drc-illegal-win
description: Any gate/key that ranks opens before DRC errors keeps illegal copper (E148 pick PSLab 475 errs; E190 finisher +64 errs on P8000); a "keep the better arm" pick (E148) won PSLab with 475 clearance errors because its key ranked opens before DRC errors; fix key + off-cap diagnose of which copper is illegal
metadata:
  type: feedback
---
When a pick/compare step reports a big win on one board (E148 PSLab plan arm 23 open vs 63), read the pick's key before trusting it: e148_pick.key was (shorts, opens, errs, vias), so an arm with 475 clearance errors beat a legal one. Constitution order: legal completion before DRC, illegal copper never counts.

**Why:** the "gain" that carried the main bet for two cycles (E140 PSLab 11, E148 PSLab 23) was never DRC-checked; the builder's typed DRC in the read caught it.

**How to apply:** in the next spec, key = (shorts, opens + nets touched by copper-rule errors, errs, vias); open a 1-step off-cap diagnose (E151) classing the illegal copper by source (planner, Freerouting vs imported plan, legalize skipped) before the next launch; add "count opens with illegal copper removed" to every pending read of that line (E149 hkc6, E148 sg2t). Related: [[plan-run-both-arms-over-time-go-sequential-check-drc]].

Repeat 10-28 (E190 last pass): the finisher's keep gate was (shorts, unconnected, errors), so it closed 18 but added errors (Aleste 22->26, P8000 335->399) and failed its pre-ruled "0 new errors". Rule for every spec with a keep/accept gate (finisher, pick, repair): write it as "keep only if shorts and errors do not rise AND opens fall", and ask for the error types of rejected tries.
