---
name: plan-candidate-set-oracle-cap
description: Site-ranking step spec put candidates on the straight pin axis only; the oracle cap was .54 so rules (.19) could not be judged (E357 s1) — spec the oracle >= .80 first
metadata:
  type: feedback
---
A ranking step must print the candidate set's oracle (best possible pick) and widen the set until it is >= ~.80 before rules or models are scored.
**Why:** E357 step 1 (11-04) sampled via-row sites only on the straight pin-to-pin axis: oracle .54, rules .17-.19, so a model step was forced without knowing whether the candidates were the problem.
**How to apply:** in any learn spec that ranks candidates, (1) use only before-routing features, (2) put the oracle check and one widening in the same step. Related: [[plan-learn-rules-first-after-template-fails]].
