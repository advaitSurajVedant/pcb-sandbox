---
name: plan-checker-right-not-rule-fits
description: Builder "rule stands, no RFC" from KiCad agreeing with our P0 checker (E584) proves the checker, not that the rule fits the goal; split the gap by rule pass/fail first
metadata:
  type: feedback
---
When designers' own boards break our legality rule and KiCad flags the same pairs, the checker is correct but the rule may still be stricter than real practice and may explain why our layouts route worse (E584: 26/35 designer boards fail P0, 60/91 real v real).
**Why:** builder wrote "rule stands, no RFC"; that answered the wrong question and would have dropped the branch the lead had set.
**How to apply:** offline split of the gap (ours v designer positions) by designer rule pass/fail (E585) before an owner RFC; keep the branch in STATUS. Also: stop a diagnose against each clause of its registered check, not the builder's new word. See [[plan-control-arm-off-base-count-moved]].
