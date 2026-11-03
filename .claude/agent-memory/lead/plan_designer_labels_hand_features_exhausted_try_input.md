---
name: plan-designer-labels-hand-features-exhausted-try-input
description: Designer layer-change labels unlearnable: hand features (E224/E280/E316 .369 vs rule .355) AND pictures+CNN (E317 held .57 vs logreg .54-.60, flat curve) -> own-run labels next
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

**Outcome 11-03 (E317):** the picture CNN also tied: held balanced acc .573/.555 vs logreg .535/.596 (0.5 = chance),
+.10 over logreg in 1 of 10 folds, curve 50->100->all flat, CNN train up to .87 (overfit), logreg train ~.60. So the
crossing label itself is barely predictable from local context. Never plan another designer layer-change label;
the next learn bet uses own-run labels (open + autopsy cause per connection; E167 worked 2/3 boards, never used).
