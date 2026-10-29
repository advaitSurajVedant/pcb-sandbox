---
name: plan-learn-label-forced-by-feature-add-rule-baseline
description: When a learn label is partly forced by one input feature (E212: 1319 of 3614 layer changes forced by a pin on the other layer), add that one-feature rule as a baseline and score the model on the unforced rows
metadata:
  type: feedback
---
A learning experiment's label can be partly decided by one input feature. In E212, 1319 of 3614 layer changes happen because an end pad sits on the other layer, and `pins_other_layer` is an input. A model can beat weak baselines (the order-kind rule's AUC was 0.57) on those rows alone and learn nothing about the real choice.

**Why:** a model that wins only on rows one feature already decides looks like a GO but tells the core's plan nothing new. Past learn experiments (36 in a row without a gain) failed when they were put to use, not when trained.

**How to apply:** in the model step's spec, (1) add the one-feature rule ("pin on the other layer means a layer change") as a third baseline; (2) report the metric on the rows that feature doesn't decide (pins_other_layer==0); (3) also leave out label-leak fields that come from the designer's copper (len, why, via_in_row). Read summary.json's reason counts before writing the spec. See [[plan-learn-test-use-with-oracle-labels-first]].
