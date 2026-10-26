---
name: plan-engine-rules-worst-class-oracle-on-own-copper
description: Own re-lay/finisher engine can't put back the router's own legal copper (E134 0/22) → its rules are wrong (worst net class for all nets); follow-up gates on an oracle check of v40's copper first
metadata:
  type: feedback
---
When our own engine fails to put back windows the router already laid legally (E134: 0 of 22 whole; worst-class
clearance 0.2/0.156 mm and width 1.0 mm applied to every net, pads inflated over a net's own pad), the rules are the
part that fails, not the search or the order. Stop by the pre-rule, and open the follow-up whose STEP 1 first runs the
engine's legality check on the router's own copper (accept >= 95% or name the rejecting rule and stop), then the
put-back sanity, and only then the comparison/learning (E137).

**Why:** E132 blamed a "default 0.2 mm"; E134 found the engine already read board rules but took the worst class
over all nets. Two steps were spent before anyone checked the engine against copper known to be legal.

**How to apply:** any experiment that re-lays or checks copper with our own engine: put "oracle: engine accepts the
champion's own copper in the same windows" in Done when of step 1, before any re-lay numbers. Relink the directives
the stopped exp carried in the same PLAN (directive read --exp, reading kept from directive show). See
[[plan-same-part-fails-across-fixes-oracle-input-diagnose]].
