---
name: plan-learn-rules-first-after-template-fails
description: When a diagnose says MODEL (E355 rows spread, 37% near pins), open the learn exp with plain rules scored on board folds first; model only if rules < bar and beats them by .10
metadata:
  type: feedback
---
E355 gate said MODEL (designer via rows: 37% within 3 mm of pins, 4 shapes). Past scalar models lost to plain rules (E275 fan start 0.93x median; E206 via spots; E317 pictures).
**Why:** 74 learn exps without gain; D006 asks for data and method thinking before training.
**How to apply:** learn step 1 = build per-candidate features + score 2-3 plain rules on held-out board folds; step 2 trains only if best rule < bar and must beat it by >= .10 (E357). See [[plan-oracle-gate-twice-final-bar]].
