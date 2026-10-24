---
name: plan-learn-bet-fails-twice-switch-to-dense-target
description: Learning bet's per-connection yes/no net failed twice (below a one-count baseline, features flip across boards) → stop with budget left, open a dense-label net (designer copper per cell) used inside the core
metadata:
  type: feedback
---
When the learning bet's sparse target (one label per connection, ~42 labelled boards) fails a second honest check and loses to a
one-feature baseline (E062: net AUC .46-.50 vs pad count .77-.85; pre-training on 109 boards made it worse), stop it with budget left
rather than spend the last steps on another diagnosis; E060 already showed the diagnosis-then-fix path ends in a peeked result.
**Why:** REPEAT WATCH "learn: 3 in a row" plus D005 ("same thing expecting different results"); a third try at the same label is the repeat.
**How to apply:** change the TARGET, not the model: a dense label (the designers' copper, one label per grid cell; E063 route-map net)
and a use inside our own router (path cost), gated by beating plain-path baselines on held-out designer boards. Re-issue the
directive's result (`directive done D<n> --result`) and re-link the standing directive to the new exp. See [[review-net-auc-below-half-bug-check-first]].
