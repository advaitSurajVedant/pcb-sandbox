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
E064 result (10-23 21:13): headroom 1 of 20 (only 20 training boards have 2+ buses), and E061's spaces cost was equal on
8 of 9: the core's choices on small/medium boards are nearly forced. So don't open a 5th learn exp without evidence that
some choice matters; leave the learn slot empty (STATUS says why + trigger) and put the step into the main bet's
large boards (E065), where a choice may exist. Mark a directive done when its idea was built and measured (D001).
