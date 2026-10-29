---
name: plan-rule-half-meets-check-count-target-before-data
description: When a learn exp's plain-rule arm gains on one board and ties on the other (E218 arm R P8000 15->20, karabas 60=60), the next step first recounts the cause on the rule's leftovers with a stop threshold, then builds model data
metadata:
  type: feedback
---
A learn experiment's plain baseline (arm R) half-met its check: P8000 trunk wires 15 -> 20 of 57, karabas-nano 60 = 60 of 87 (E218, 2026-10-29).
The model arm (arm M) was meant to fix the same cause (pads blocking trunks, 65% before the rule).

Rule: spec the next step as part A first, one foreground call: rerun the diagnose split (E217's blocker tool) on the rule's leftovers, with a written stop line (< 8 pad-blocked wires over both boards -> stop the exp, "no target left"); only then part B, the data set and a plain baseline map with its held-out AUC. No training in the same step.

**Why:** a rule can remove most of the cause the model was meant to learn; building a 379-board data set for a cause that no longer blocks wastes 2-3 builder steps (cf. [[plan-diagnose-says-rule-fix-learn-directive-rule-as-baseline]]).

**How to apply:** whenever a baseline arm lands before a model arm, the model step starts by recounting its target cause on the baseline's output, with the stop number in the bead.
