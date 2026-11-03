---
name: plan-class-floor-hit-by-added-class
description: A step-1 "class under 10%" stop line hit by a class the builder added (E317 "both" 8.3%) — re-read the spec's classes; split into yes/no labels instead of stopping or merging
metadata:
  type: feedback
---
When a learn experiment's data step reports its class-floor stop line hit, check whether the rare class was in the spec.
E317 (11-03): spec named 3 outcomes (bundle dives, other dives, neither); builder added "both" (8.3% < 10%). Ruling:
two yes/no labels (A bundle dives = bundle+both .302, B other dives = single+both .275), no information merged away.
Also check the plain rule isn't constant on the data (narrower-dives always said "single": bundles have >= 3 wires, so .5
balanced) — then the hand-feature model is the only real baseline.

**Why:** stopping on a class the spec never asked for kills a directive's experiment (D006) on a formatting choice;
merging "both" into "neither" would mislabel 8% of dives.
**How to apply:** at PLAN, compare step-1 classes with the exp's change text; spec multi-label heads when outcomes overlap.
Related: [[plan-binned-majority-empty-at-low-base-rate]], [[plan-designer-labels-hand-features-exhausted-try-input]].
