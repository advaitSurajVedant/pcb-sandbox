---
name: plan-designer-labels-exhausted-own-run-order
description: After two headroom checks on designer via/layer labels both fell under the 20% gate (E280 local, E281 + pre-route context, best 10%), the learning bet moved to labels from our own finisher runs, with an order-matters precondition (ALONE vs SEQUENCE) before any training (E282).
metadata:
  type: project
---
Designer via/layer choices near bus pin rows are not learnable from pre-route inputs at the 20% gate: E280 (local inputs, binned) and E281 (+ crossing bundles, pads per layer, planes; logistic/MLP, 5 board folds) best gains 5/9/10% on 15462/842/1658 labels.

**Why:** a third input tweak on the same labels would repeat; the owner's D006 asks for data thinking first.

**How to apply:** do not plan another designer-label via/layer learner unless the inputs are of a new kind (e.g. parsed keep-outs, the designer's own routed neighbours). For a learner on our own runs, write a precondition stop line first (E282: (ALONE - SEQUENCE) + untried < 10 = order is not the lever). See [[plan-learning-headroom-before-training]], [[plan-headroom-none-add-context-not-retrain]].
