# RFC: retire "lay bundles first" as the main line

In short: the last planned test of laying the designer's bus copper first on karabas-nano came back negative. With that copper locked, the board ends with about twice as many unfinished connections (104 over three runs, against 55 for the plain router). The question: do you agree to stop treating "lay bundles first" as our main line? Option A (my pick): retire it and move the effort to the remaining failures (wires in the way, and via-needing connections). Option B: keep it, and try once more with a much bigger time budget. With no answer, A is what the plan assumes.

## Evidence (informational, E520, 3 seeds)
- Plain: 22/18/15 opens. Designer copper locked: 35/33/36.
- Opens on the locked bus's own nets: 11 -> 0. Opens on all other nets: 44 -> 104.
- Extra opens by cause: free path +10, needs a via +29, wires in the way +13. Not mostly "ran out of time" (free-path class), though the locked arm used 97% of its budget.
- Nothing was deleted by clean-up in either arm.
- Pre-registered gate (total <= plain-9 and other nets <= plain+3) failed by a wide margin.

## Options
- A retire: frees builder steps for P8000/ExG failures. Cost: no bus-based gain on karabas.
- B retry with 2x budget: tests the time doubt only; the via-class excess suggests little to gain.
