---
name: plan-designer-labels-hand-features-exhausted-try-input
description: Designer-label learn exps all used a few hand features and one data size (E224, E280, E283, E316 fair .369 vs rule .355) -> next learn tests input richness + learning curve (E317), not a new label
metadata:
  type: feedback
---
Every designer-board learning check so far (crossing yield E224, via near pin E280/E281, bundle rank E283, via rows
E316) used a handful of hand features at one data size and lost to or tied a plain rule. E316's fair redo: logreg held
F1 .369 vs rule .355, train .40, so the inputs, not the fit, are the limit.

**Why:** a new label with the same thin input repeats the same failure; D006 asks how the data is fed in (whole board,
sections, which info) and whether more boards help, which no check measured.

**How to apply:** before another designer-label learn exp, ask for a richer input (local board picture per layer, CNN on
GPU) and a learning curve over board count (100/200/all) against the rule AND the hand-feature model (E317). If the
picture model also ties the rule, the designer-label route for layer changes is done: say so in D006's result.
Related: [[plan-binned-majority-empty-at-low-base-rate]], [[plan-designer-labels-exhausted-own-run-order]].
