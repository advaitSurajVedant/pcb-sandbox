---
name: plan-designer-arm-passes-own-plan-fails-new-planner-exp
description: When a layer test passes on the designer's path but fails on our own plan (E238 39/44 vs 12/44), stop it and open a planner experiment, not an extension
metadata:
  type: feedback
---
E238 (10-30): ribbon wire layer laid 39/44 legally on P8000's designer paths but 12/44 on our planner's output (2.5 mm cell chain, no via rows, 3-12 mm off). The failing part moved from the layer to the planner, so I stopped E238 with the lesson and opened E239 (spine planner: exact centreline per bus, room for n lanes, via rows) with the same 3-arm trace test (S new / K old plan / D designer).

**Why:** one idea per experiment; extending E238 for planner work would hide which part changed. Also the builder logged step 3 twice again (start + result), so lab showed 4/4 at 3 real steps.

**How to apply:** when a designer-input arm passes and the own-input arm fails, the next exp changes the input producer and keeps both old arms as controls with their numbers in the bar. See [[plan-builder-double-step-log-inflates-budget]].
