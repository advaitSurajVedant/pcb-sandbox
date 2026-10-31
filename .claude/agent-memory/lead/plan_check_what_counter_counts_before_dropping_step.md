---
name: plan-check-what-counter-counts-before-dropping-step
description: Before dropping a step as "can't win back the metric", check how the metric counts the failing items (E284: kept mm loss sat in open laned nets, which a finisher join could restore whole)
metadata:
  type: feedback
---

Before dropping a candidate step because "it can't move the metric", check how the metric treats the failure it would fix.

**Why:** At c115832 I dropped the finisher re-read on E284's lane boards ("closes opens, cannot win back 352 mm kept"). The split (E284 s7) then showed the kept-mm loss sits in laned nets left open (karabas +8/+12), so joining them may restore whole lane lengths; E288 reopened exactly that step a cycle later.

**How to apply:** when a fix targets opens and the judge is length or share, ask the split first: is the lost length on nets that are open (recoverable by a join if the copper survives) or on routed nets laid apart (not recoverable)? Spec copper survival on the open nets as part A. See [[plan-proxy-moved-target-did-not]].
