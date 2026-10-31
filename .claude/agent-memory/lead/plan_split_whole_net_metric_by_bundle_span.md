---
name: plan-split-whole-net-metric-by-bundle-span
description: A whole-net metric (weave a3) split by "nets of a laid group" overstates what a ribbon can reach; restrict the class to the bundle's own span between its end parts (E278 s3)
metadata:
  type: feedback
---
When I spec a split of a per-net metric by bundle class, the class must be the bundle's own span (copper between its two end parts), not every sample on the bundle's nets.

**Why:** E278 s3 split karabas weave 601 mm into "laid-group 346 mm" and passed my <150 stop line, but 309 mm of it lay on the J5-RN4/RN5 nets' long 80-276 mm routes to other pads, while the bundle is 8 mm pin to pin and its ribbon 3.4 mm. The stop line passed on a class the ribbon can't touch, costing the last budget step.

**How to apply:** In any "where does metric X lie" diagnose spec, name the span (inside ribbon/bundle segment vs outside) and put the stop line on the inside share. Related: [[plan-stop-line-one-denominator]], [[plan-weave-is-same-part-neighbours-not-crossings]].
