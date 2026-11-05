---
name: plan-variant-pick-headroom-too-small
description: E372 more data (62 train boards) still lost to plain rule; perfect variant pick adds only .03 share vs designers 5x — learn the pair list (E376) instead
metadata:
  type: project
---
E372 (11-05): per-group plan-variant model on 62 training boards: train CV .356 vs rule .362, dev +.046 (bar +.10), pick kept 22% of best-of-8 gain. Best-of-8 itself only lifts share .1588 -> .1888 while designers keep ~5x more.
**Why:** learning among our own plan variants caps at a tiny oracle; more data did not move train CV above the rule.
**How to apply:** before any learn exp, compare its oracle headroom with the designer gap; prefer targets learned from designer boards (E376 pair list). See [[plan_learn_on_dev_lay_too_few_boards]].
