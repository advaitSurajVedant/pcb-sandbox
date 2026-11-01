---
name: plan-noise-test-reroutes-oracle-best
description: A label-noise re-route test must include the oracle-best layout, not only the model/baseline picks (E297 s2: swapped p0 for best)
metadata:
  type: feedback
---
When a learning check says "room to learn" from a best-of-N pool (E292: best beats champion by 3+ opens on 5/8), the noise re-route test must re-route the ORACLE BEST layout too, not only the model pick, a baseline and placement 0. Max over N noisy draws is biased low; if the best doesn't stay best when routed again, the room was routing noise and no model can learn it.

**Why:** E297 s1 model won 4/8 with rank correlation ~0 (luck-like); the builder's launcher re-routed model/wl/p0, which can't tell whether the target itself is real.

**How to apply:** in any re-route/noise spec, picks = model, plain baseline, oracle best; stop line = best's re-routed mean not below the pool mean on most boards. Related: [[plan-partial-rows-decide-diagnose-early]], [[plan-spread-check-empty-by-construction]].
