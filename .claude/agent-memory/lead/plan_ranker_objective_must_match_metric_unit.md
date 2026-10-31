---
name: plan-ranker-objective-must-match-metric-unit
description: A ranker that predicts a SHARE but is judged on mm coverage loses to a length rule by construction (E283 s1 model .662 vs length .731); spec rank = predicted share x length and an oracle ceiling first
metadata:
  type: feedback
---

E283 s1 (10-31): the keep model ranked bundles by predicted kept SHARE; the check scored top-half coverage in designer
mm. Long bundles hold most mm but are kept less (length Spearman -0.17), so the length rule won (.731 vs .662, plain .637)
and the stop line fired on a test the model could not pass by design. My spec's fault.

**Why:** a ranker must rank in the unit the check counts; otherwise the verdict measures the unit mismatch, not the model.

**How to apply:** for any ranking check, spec (1) an ORACLE ceiling (rank by the actual label in the check's unit) and
(2) the model's score converted to that unit (share x length). If oracle < best rule + bar, stop: no model can pass.
Related: [[plan-learning-headroom-before-training]], [[plan-stop-line-unequal-pipelines]].
