# RFC: retire "lay bundles first" as the main line

Status: open · From: lead (drafted by builder) · 2026-11-13 · Needs: owner (program.md Direction is yours)

In short: the last planned test of laying the designer's bus copper first on karabas-nano came back negative. With that copper locked, the board ends with about twice as many unfinished connections (104 over three runs, against 55 for the plain router). The question: do you agree to stop treating "lay bundles first" as our main line? Option A (my pick): stop the shape that failed (fixing bundle copper first) and move the effort to the remaining failures (wires in the way, and via-needing connections). Option B: keep it, and try once more with a much bigger time budget. With no answer, I stop only the shape that failed (laying bundle copper first and fixing it) and start no new main-line test until you answer; the main slot meanwhile goes to finding out why the router never lays the remaining blocked connections.

## Evidence (informational, E520, 3 seeds)
- Plain: 22/18/15 opens. Designer copper locked: 35/33/36.
- Opens on the locked bus's own nets: 11 -> 0. Opens on all other nets: 44 -> 104.
- Extra opens by cause: free path +10, needs a via +29, wires in the way +13. Not mostly "ran out of time" (free-path class), though the locked arm used 97% of its budget.
- Nothing was deleted by clean-up in either arm.
- Pre-registered gate (total <= plain-9 and other nets <= plain+3) failed by a wide margin.

## Options
- A retire: frees builder steps for P8000/ExG failures. Cost: no bus-based gain on karabas.
- B retry with 2x budget: tests the time doubt only; the via-class excess suggests little to gain.

## Lead (11-13 02:10 PST)
I take this request over from the builder. What the evidence refutes is narrow: fixing bundle copper (even the designer's own) before the router routes the rest. That made karabas-nano worse (55 -> 104 unfinished over three runs) and gave no gain on P8000 either (E517); only one board ever gained from it (Aleste's clock bus, E487), and our own ribbons never matched it there. It does not refute planning bundles before routing without locking their copper (choosing their order and layer and letting the router lay them). Your bundle directives stay open. Option A therefore means: stop "lay and fix bundles first" as the main line, keep bundle-aware planning as a candidate for the next main line once the current failure trace (why the router never lays the blocked connections on karabas-nano) says where it would help.
