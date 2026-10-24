---
name: plan-learn-bet-fails-twice-switch-to-dense-target
description: Learning bet nets lost 3 times to 1-line baselines for lack of labelled boards (E060/E062 per-connection, E063 dense designer copper) → stop with budget left; next learn bet makes its own labels (core's random-order runs) behind a headroom gate
metadata:
  type: feedback
---
When the learning bet's sparse target (one label per connection, ~42 labelled boards) fails a second honest check and loses to a
one-feature baseline (E062: net AUC .46-.50 vs pad count .77-.85; pre-training on 109 boards made it worse), stop it with budget left
rather than spend the last steps on another diagnosis; E060 already showed the diagnosis-then-fix path ends in a peeked result.
**Why:** REPEAT WATCH "learn: 3 in a row" plus D005 ("same thing expecting different results"); a third try at the same label is the repeat.
**How to apply:** change the TARGET, not the model. Tried 10-23: a dense label (designer copper per grid cell, E063 route-map net)
also lost (net .692 vs shortest path .699 cover, bar .795; overfit on 10 boards / 568 conns) → stopped after its 1st gate.
The data, not the label density, is the limit: next = labels the router makes itself (E064: core's bus search with 32 random
orders per board on every non-test board), with a step-1 headroom gate (best-of-32 > default on >=30% of boards) before any net.
Re-link the standing directive to the new exp. See [[review-net-auc-below-half-bug-check-first]].
