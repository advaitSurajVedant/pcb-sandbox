---
name: plan-one-board-gate-pass-with-looseness-caveat
description: A gate that passes on one board with the builder's own "rule too loose" caveat (E448 s2) is neither met nor failed; tighten and re-gate before lay/launcher
metadata:
  type: feedback
---
E448 s2: per-gap pool cut no-path ribbons 51->5 (Aleste, gate <=25 met) and 11->6 (karabas, gate <=5 missed by 1), but builder flagged "left 89->0" as a sign the pool admits sides off the pin row.

**Why:** a pass driven by a loose rule would carry into a launcher step and a gpu-run slot before anyone checks it.
**How to apply:** spec the next step as tighten + re-count with a looseness count, a two-way gate (stays -> lay and measure side-by-side mm; reverts -> stop with lesson), and put the bundle measure (sbs mm) in the gate (see [[plan-fewer-fails-less-adjacent]]). Don't spec the routed launcher yet.
