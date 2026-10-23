# Bundle core (approved 2026-10-23)

## Why
The grouping model was trained and tried on 2026-10-21: 91 designers' boards labelled, 449 bundles, a PyTorch model
that predicts them about as well as the rule "nets that share a part". The decisive test: with the designers' own
groups, none of the unclean boards came out clean. The open connections come from Freerouting, which runs out of time
on the large boards with about 50 left. Better groups only pay once the router that places them is ours.

## The core, step by step
1. Grid per copper layer at the rule set's pitch; pads and keep-outs as obstacles.
2. Groups as ribbons, lanes in pin order.
3. Corridor search for each ribbon (A* over passages with their room in lanes), hardest first.
4. Draw each ribbon lane by lane at the minimum pitch; vias of a layer change in one block.
5. No room: shift a blocking bundle, re-route it, change its layer; single wires last.
6. Freerouting for what is left, bundles fixed; then the finishing step, the repair loop, teardrops.

## The net
Once the core works (M1), its move choices become a search guided by a small network: it proposes moves and estimates
how close the board is to clean, learning from the core's own runs. It counts when it beats the fixed move order.

## Milestones
M1 by builder step 4 (small and medium boards, legal, at least the champion's clean boards); M2 by step 8 (fewer open
connections than the champion on at least 8 large boards, one more large board clean); M3 by step 12 (the guided search
beats the fixed order). The line parks only after step 12 with neither M2 nor M3.
