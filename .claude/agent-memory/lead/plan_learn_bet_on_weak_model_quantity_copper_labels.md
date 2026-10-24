---
name: plan-learn-bet-on-weak-model-quantity-copper-labels
description: When the empty learning slot's trigger fires (a new planner exists) and the planner's own estimate is the weak part, the learn bet = learn that quantity from real copper (thousands of labels per board), split by board
metadata:
  type: feedback
---
When a new core component exists whose verdict rests on one rough estimate (E074 traffic planner: geometric tile-edge
capacity; plan overfull on 15 of 17 boards, often where Router v40 really fit wires), make the learning bet learn
THAT estimate from real copper (wires crossing each tile edge in v40's stored routed boards, q90 model), not another
"which connection stays open" net (E060/E062/E064 lost: few labels, no headroom).

**Why:** 4 learn tries lost for lack of labels or a choice that mattered ([[plan-learn-bet-fails-twice-switch-to-dense-target]]);
copper gives thousands of labels per board and the planner's room verdict is a choice that matters now (E075, 10-24).

**How to apply:** split by BOARD (all 3 runs of a board on one side); check = the planner's verdict with learned vs
geometric capacity against v40 clean-in-all-runs on held-out boards (balanced accuracy, pre-ruled margin), so a
trivially large capacity cannot win. Pair its step 1 with the main bet's job launch (blocked-by the main bet's task).

**Censored labels (E075 s1, 10-24):** copper shows what a router PUT through an edge, not what FITS (88% of edges 0,
used edges 1.1 mean), so a q90 model on all edges learned "~1 everywhere" = a usage guess, useless as capacity. Spec
from the start: train on USED edges only and use cap = max(prior estimate, learned) (only raises where copper proves
more fit; geometric was below real copper on 11% of used edges). Keep the raw model informational, off the bar.
