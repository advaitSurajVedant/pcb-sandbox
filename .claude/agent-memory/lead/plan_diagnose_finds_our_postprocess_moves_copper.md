---
name: plan-diagnose-finds-our-postprocess-moves-copper
description: When the router's output is legal in its own file but illegal after our read-back (E168: widen_ses_to_class ate ExG gaps), open a bug-fix exp with replay-on-saved-file step first, full board second, Referee third
metadata:
  type: feedback
---
A diagnose that compares the router's raw output against our imported copper can find the fault in our own post-processing,
after several earlier diagnoses blamed the router (E147, E150, E166 all said "Freerouting's spacing"). E168: session gaps
0.2516 mm (all legal) vs imported 0.119 mm; the gap lost ≈ (class width − necked width)/2, i.e. our widen-to-class step.

**Why:** E150 compared widths on the first pass only and missed necked wires; three steps went to the wrong part.
**How to apply:** when a diagnose blames the router underneath, ask for the raw-file vs imported measurement before ruling.
When it names our step, open a bug-fix exp (--bugfix, budget 3): step 1 replay current vs fixed on the saved raw file
(foreground, pre-ruled GO numbers), step 2 one full run on the target boards + version add, step 3 Referee scoring
task chained by bd dep. Keep a side finding on another board (P8000 hole clearance) as its own 1-step diagnose.
Related: [[plan-router-breaks-own-rule-check-width-import-first]].
