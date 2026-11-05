---
name: plan-random-seed-variant-pick-unlearnable
description: Picking which random-seed plan variant wins from board-level counts failed (E370 .0844 vs fixed pair .0816, best-of-8 .1485); learn the per-item choices inside the variants instead (E371)
metadata:
  type: feedback
---
A board-level model choosing among random-seed variants has nothing to read: the seed, not the board, decides the winner (E370, 29 boards LOBO, 11% of best-of-8 gain, needed 60%).
**Why:** variants differed by random per-group choices (trunk yes/no, order, first layer); board counts carry no signal about a seed.
**How to apply:** before speccing a "predict the best variant" learner, check what the variants vary; if random per-item choices, learn per item (rows = board x variant x item) and gate on held-out rank correlation vs a plain rule first. See [[plan-best-of-k-proxy-check-on-rows-first]].
