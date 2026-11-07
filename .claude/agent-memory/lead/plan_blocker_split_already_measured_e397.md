---
name: plan-blocker-split-already-measured-e397
description: Before tallying who blocks wires-cause opens at PLAN, check E397 (done) — autopsy json has no bundle membership (via_plan.bundles is a count)
metadata:
  type: feedback
---
At PLAN 11-07 c131859 I spent 4 calls tallying blockers of wires-cause opens by own-bundle vs foreign from runs/autopsy/<run>/<suite>/<board>.json; via_plan.bundles is an int, no net membership, so the split was unmeasurable. E397 had already measured it (v63 run 2: 27 of 50 blocked only by Freerouting wires, 19 trunks+FR, 2 trunks only; trunk-blocked only on Aleste and karabas).
**Why:** exp similar on the diagnose idea found it at once; the raw-json hunt wasted PLAN calls.
**How to apply:** for "who/what blocks" questions run `lab.py exp similar` first; per-bundle membership needs `autopsy.py bundles <input> --routed --designer --json` (a builder read).
