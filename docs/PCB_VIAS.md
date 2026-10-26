# pcb 8.4: bundles, layers and vias (the via plan, approved 2026-10-26)

## What you saw
On OpenHardwareExG_Shield the designer takes the chip's signals out to the connector column on one layer, side by side,
with no vias: the pins leave the chip in the same order they reach the connector, so nothing has to cross. Router v40
puts vias and inner-layer detours all over that section. It doesn't use too many vias overall (103 against the
designer's 147 in its e11 run); they are in the wrong places: where none are needed, and missing where they are.
On this 4-layer board the designer keeps signals on the outer two layers and fills the inner two as ground and power
planes; Router v40 runs signals on all four.

## Why
Freerouting routes one connection at a time and takes whatever layer is free at that moment. Nothing decides, before
routing, which signals belong together (a bundle) and which ones must change layer. That decision is what makes a
designer's board clean.

## What changed
1. The order test, in the autopsy: for every pair of parts joined by 3 or more connections, sort the ends across the
   bundle on both parts; the longest run in the same order (the longest increasing subsequence) can go side by side on
   one layer with no via. The rest are the bundle's crossers: they change layer, as their own group.
2. New numbers per board, in the Diagnosis tab and the lead's brief: connections the order test puts on one layer, how
   many we and the designer kept so; our vias on nets one layer could carry against the designer's on the same nets;
   the designer's plane layers and the signal wire we lay on them.
3. Unfrozen: Freerouting's via cost, its preferred direction per layer, and which layers carry signals.
4. Three experiments: our own bundle and layer plan handed to Freerouting; planes kept as planes with vias made to
   cost; and a measurement of which signals the designers bundle on their ~800 boards, to check the order test against
   them (a learned model only where the rule falls short).
