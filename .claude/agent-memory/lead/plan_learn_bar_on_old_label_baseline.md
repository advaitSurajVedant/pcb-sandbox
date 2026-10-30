---
name: plan-learn-bar-on-old-label-baseline
description: E224 learn bar ">=71% (rule 61%+10)" was set on the rule's score under the OLD label; the re-cut label dropped the rule to 53%, so the model's +11 pts still hit the absolute stop line
metadata:
  type: feedback
---
When a learn step re-cuts its labels, write the bar relative to the baseline computed on the SAME labels in the SAME step ("beat the rule by >= 10 points"), not as an absolute number from an earlier diagnose.

**Why:** E224 (10-29) set GO >= 71% / stop < 66% from E221's rule 61% (3 mm via window). Step 1 re-cut the label (whole-net main layer); the rule fell to 53.1%, the MLP got 64.0% (+11 pts, macro-F1 0.61 vs 0.16) and still hit the stop line. The stop was kept anyway (the use step was moot: E223 re-lay had no room), but the bar decided nothing about the model.

**How to apply:** In any learn exp whose step 1 changes the label, phrase the check as a margin over the baseline on the new label (E226 does: "rule's numbers computed on the same labels in the same step"). Also check train vs held-out gap (E224 94% vs 64% = board memorised) before a use step. See [[plan-diagnose-no-rule-learn-spec-torch-only]].
