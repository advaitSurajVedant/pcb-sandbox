---
name: plan-seed-not-comparable-rewrite-nogain-branch
description: E511 own seed built with 0 vias, 250 mm v designer 10 vias, 370 mm → a NO-GAIN can't refute the premise; rewrite branch before launch, add in-context arm
metadata:
  type: feedback
---
When the builder's substitute seed differs in kind from the oracle (E511: FR bus-alone route 0 vias / 250-268 mm v designer 10 vias / 361-391 mm), a pre-registered NO-GAIN -> "Direction RFC" branch rests on a confound.
**Why:** a via-free first-routed bus is not a planned ribbon; its loss says nothing about planning (advisor 11-11).
**How to apply:** at the PLAN after the build step, read the seed's mm/vias v the oracle's; rewrite NO-GAIN to "next seed with vias"; add a same-job arm from the champion's own in-context copper if it costs no extra wave (12 runs at <=6 = 2 waves like 9). Also check closed-list ideas by mechanism (E482 staged) before launch. [[plan-only-win-test-seed-source-before-direction-rfc]]
