---
name: plan-diagnose-says-rule-fix-learn-directive-rule-as-baseline
description: Diagnose for a learning directive says a rule fix, not a model (E217 pads block 65%) → one learn exp whose arm R = the rule (main bet uses it) and arm M = reuse of an old trained net (E076 U-Net)
metadata:
  type: feedback
---
When a diagnose run for the learning directive (D006) finds the failure is a planning bug (E217: other nets' pads block 37/54 failed core trunk wires, order only 28%), don't park the directive behind a rule-only core exp. Start ONE learn experiment (E218) whose plain baseline arm R IS the rule fix (built first, so the main bet can use it at once) and whose model arm M reuses an earlier trained net (E076's corridor U-Net on 900 designers' boards) instead of training from zero.

**Why:** 3-exp cap (E208 scoring, E216 main bet) left one slot; a rule-only exp would leave D006 with no running experiment (parking), and a model-only exp would delay the main bet's pad fix. exp similar listed E076 only as "related" — read the related list for reusable models.

**How to apply:** check `lab.py exp similar` related hits for an existing model/data (bd search E<n> for its tasks) and name them in step 2's spec; order the rule arm's bead after the current main-bet launch/read beads with bd dep add. See [[plan-learn-label-forced-by-feature-add-rule-baseline]].
