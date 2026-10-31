---
name: plan-learning-headroom-before-training
description: Learn bet lost to a plain rule because labels were bimodal, found only after training (E275 2.89 vs 3.11 mm, rule 1.75 on targets) → measure binned-majority vs rule headroom first (E280)
metadata:
  type: feedback
---
Before a learning experiment trains, spec a headroom step: plain rule's held-out error, a per-feature-bin majority/median
baseline's error, label count, and a split test (share of bins holding both answers at 30-70%). Train only where the binned
baseline already beats the rule by >= 20% with >= 300 labels.

**Why:** E275 (fan start, 576 bundles, 210 boards) spent 3 steps to learn its labels split in two (far-end fans on 40-55 mm
runs) that its inputs could not see; model 2.89 vs median 3.11 mm held-out, worse than the 45-degree rule on the target
boards (1.92 vs 1.75). Learn lever is 50 in a row without a gain; order learning (E064, E158, E132, E157) and corridor
learning (E063, E218, E220) were already ruled out.

**How to apply:** new learn exp → step 1 = this table (or a 1-step diagnose like E280); stop line = no row passes.
Related: [[plan-learn-baseline-arm-wins-promote-it]].
