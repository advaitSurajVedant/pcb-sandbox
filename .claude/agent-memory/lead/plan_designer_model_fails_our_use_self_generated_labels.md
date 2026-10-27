---
name: plan-designer-model-fails-our-use-self-generated-labels
description: A designer-taught model failed twice as our take-back picker (E149 threshold, E153 ranking 3/3 worse) → next learn exp makes its own labels from many cheap runs of our stage, pre-ruled spread check first (E157)
metadata:
  type: feedback
---
When a model trained on designers' boards (E145, 0.821 BA) fails twice at choosing what to do with OUR plan (E149 share by threshold, E153 ranking at fixed share: PSLab 16 vs 11, 120-ch 45 vs 4, karabas 71 vs 31), stop the use: its label describes designers, not which of our wires block others. The next learn exp generates its own labels from many cheap runs of our own stage (planner-only, random orders, partial score + legal laid count), and step 1 is a pre-ruled spread check (STOP if the outcome moves <5% across 20 orders or a run takes >120 s).

**Why:** E141 had too few labels (18 boards, few runs each); E064 found bus order didn't matter to the core. Self-generated runs fix the label count; the spread check catches "order doesn't matter" in one step.

**How to apply:** same cycle a scoring verdict frees a promised slot, open the queued fix too (cap = main + fix + learn) and relink directives left with only done/stopped exps (D005→E155, D011→E156). See [[plan-learn-slot-freed-stays-learn-queued-fix-waits]], [[plan-directive-orphaned-after-exp-stop]].
