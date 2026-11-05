---
name: plan-learn-on-dev-lay-too-few-boards
description: Learn models fitted on the ~27 dev lay boards lose to plain rules (E370, E371); grow data on training boards first (E372)
metadata:
  type: feedback
---
A per-group model fitted on 27 dev-v2 lay boards (2280 rows) lost to the plain rule pooled (Spearman .228 vs .323) though it won within boards (.477 vs .441); the board-level picker (E370) failed the same way.
**Why:** the variants differ by random seeds (order, layer) with few rows per group; the owner (D006) says a couple hundred boards is the minimum.
**How to apply:** before another learn step on lay outcomes, spec a data step that runs the lay on ~200 training boards (~/pcb-data/pcbench, never dev or holdout) and tests on the dev lay boards the model never saw. See [[plan-random-seed-variant-pick-unlearnable]].
Update 11-05 (E369 stop): on the scoreable plain layer rule the best-of-8 ceiling is only +.016 (V0 .1277, BO8 .1438); the +.031 came from the arm that read the designer's layers. Check a learn bet's ceiling on the scoreable arm before a 200-board job; E372 pick bar rebased to >= .1358.
