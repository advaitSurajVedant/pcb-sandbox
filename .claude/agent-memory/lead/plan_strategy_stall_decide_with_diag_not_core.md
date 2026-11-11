---
name: plan-strategy-stall-decide-with-diag-not-core
description: When the strategy step stalls and I must pick the core bet myself while my own "no new core" lines stand, open a 2-step diagnose that separates the mechanism (E502, 11-10)
metadata:
  type: feedback
---
When the strong-model strategy step stays unrun (00:05 request still pending 20 h later on 11-10) and my own standing lines say "no new seeded-copper core exp" plus "no core before block-first's verdict", don't open a core experiment to fill the idle builder. Open a diagnose experiment (budget 2; it doesn't take a slot or add to the core repeat count) that separates the open mechanism. E502: our bus's x-y on the designer's layers, decided by seed mm kept at the first Freerouting snapshot, a large effect, not by final opens inside a noise band of 7.

**Why:** the advisor flagged that a core exp would contradict two of my own standing lines, and that exp-similar hits (E478/E383/E463/E315) were the same mechanism. The diagnose answers the open question E495 left ("observed, not tested").

**How to apply:** pre-register LAYER/PATH/GAP bands. Have step 1 run with no job and check that the oracle arm takes only the variable under test from the designer (see E474's contamination case). Give step 2 a load and CPU gate so it doesn't wait on the whole Referee queue. Don't log `think` again.
