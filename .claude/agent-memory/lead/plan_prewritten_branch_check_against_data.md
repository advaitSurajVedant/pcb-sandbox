---
name: plan_prewritten_branch_check_against_data
description: Pre-written PLAN branch ("LANE ORDER -> lay-order at J5") did not match what the diag data showed (E468 s2: via-on-lane inside exit zone) → shape the next exp from the tables, not the call word
metadata:
  type: feedback
---
A diag step's call word can match a branch I wrote last PLAN while the tables say something else. E468 s2 called LANE ORDER; my pre-written branch was "lay-order exp at J5", but Table A/B showed our lanes already on the far layer and 8 of 11 misses = designer 0.8 mm vias on our 0.45-pitch lanes inside the zone. The right next exp (E469) cuts the ribbon out of the zone and puts stub + via per pin.

**Why:** the call vocabulary was fixed before the data; the builder's own suggestion (via row at 1.0 pitch, lanes between) also failed arithmetic (1.0 - 0.8 = 0.2 mm, no lane fits).
**How to apply:** at PLAN after a diag, read the tables, check any builder geometry suggestion by arithmetic (pitch - via vs lane + clearances), and let the step-1 dry fit test the removal variant the diag skipped. See [[plan_mixed_call_measure_discriminator_first]].
