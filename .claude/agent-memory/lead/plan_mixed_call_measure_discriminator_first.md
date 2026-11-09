---
name: plan-mixed-call-measure-discriminator-first
description: Diagnose returned MIXED (E468 s1 15/26 between bars 13 and 20) and the builder's own hint predicted the obvious version under the gate; spend the diag's last step on the fact that splits it
metadata:
  type: feedback
---
When a diagnose returns the in-between call (E468 s1: designer exits on our lay 15/26 SMD, bars LANES <=13 / END SHAPE >=20) and the builder's "next version" hint itself predicts ~15/26 (< gate), don't open that version. Find the unmeasured fact that splits the branches (here: designer's same-bus mm by layer inside each escape zone, and a dry fit with our in-zone lanes moved to the non-pad layer + cut vias at 1.0 pitch, since lanes are 0.45 mm apart, E466) and spend the diag's remaining step on it (E468 s2, pcb-irf15).
**Why:** blockers were own-bus lanes on the pad layer; a path search on that layer can't cross them without a via, so an end-shape version was predicted to fail by its own diagnosis.
**How to apply:** at a MIXED/in-between call, check the hint against the gate; if under, one more no-job measurement with a control (s1 numbers) before `exp new`. Related: [[plan-two-dryfit-fails-run-skipped-control]].
