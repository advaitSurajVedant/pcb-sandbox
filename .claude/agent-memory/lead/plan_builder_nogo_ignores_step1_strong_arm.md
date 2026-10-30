---
name: plan-builder-nogo-ignores-step1-strong-arm
description: Builder asked to close a learn exp NO-GO after a short retrain, while its own step 1 table already had a strong arm on the target board (E228 120ch 12/16 vs rule 0)
metadata:
  type: feedback
---
E228 (10-30): builder's step 3 retrain without copper ran 3 epochs (loss flat 5.39->5.29, train hit 0, held-out 2% vs rule 8.3%) and asked for NO-GO. But step 1's table showed the OLD model with copper channels zeroed at 46.7% pooled (120-channel 12/16, rule 0/16; PSLab 2/14 = rule) — and the use test on the board (E204 harness) had never run. I extended +2 and spec'd the use test with that model.
**Why:** a flat-loss short training is a void training, not a verdict; my own "epochs < 9 min" cut caused it. The NO-GO rule needed BOTH halves (zeroed model at rule level AND retrain < 2x).
**How to apply:** before accepting a learn NO-GO, re-read every step's table against the check's exact wording; a model that never trained (train hit ~0) voids, it doesn't decide. lab.py syntax: `exp budget E<n> --add N --why "..."`. Leak-check target boards against the training split before trusting a target-board hit rate.
