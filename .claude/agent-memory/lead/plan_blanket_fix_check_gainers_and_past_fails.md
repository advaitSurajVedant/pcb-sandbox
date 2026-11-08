---
name: plan-blanket-fix-check-gainers-and-past-fails
description: Builder's stop rule named "fix lanes through pass 1" (E457) but pass 1 raised 3 of 5 bundles and E312 already failed fixed lanes on karabas → per-lane crosser count first (E458)
metadata:
  type: feedback
---
A diagnose that finds "step X erases what we planned" (E457: Freerouting pass 1 erases J5->U6) tempts a blanket version (fix all lanes). Before opening it, read the same table for what step X *improved* (pass 1 raised J6->U2, U1->U2, J5->RN5; 502->998 mm) and `lab.py exp similar` lessons (E312: fixed lanes on karabas block 32/38; E329: movable +7000 mm Aleste).
**Why:** a blanket fix would freeze the gainers and repeat E312.
**How to apply:** make the version's unit per-lane (crossers, planned vs after mm); when slots are full (4/3, all scoring), pull that count forward as a 1-step no-job diagnose so the builder isn't idle and the version opens ready. Related: [[plan-diag-where-then-unit-before-version]].
