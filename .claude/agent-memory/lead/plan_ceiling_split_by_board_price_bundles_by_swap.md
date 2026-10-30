---
name: plan-ceiling-split-by-board-price-bundles-by-swap
description: Designer-copper ceiling split by board (E227 P8000 8 < v40 18, ours 32-34; karabas 34 > v40, via 22) → follow-on prices each of our bundles by one-bundle swaps on the GO board (E229)
metadata:
  type: project
---
E227 (10-30): with the designer's bundle copper fixed, Router v40 left 8 opens on P8000 (v40 alone 18, our core's bundles 32-34) but 34 on karabas-nano (v40 10-22; 22 of them need a via; FR ran to its clock). First evidence that plan-first can beat v40 on a dense board; the GO/NO-GO bars were written for both boards and the result fell between them.

**Why:** a split ceiling means the order works where layer-change room exists (P8000) and our laying is the loss there; on the densest board the hand-off itself runs out of via spots.

**How to apply:** follow on where the ceiling says GO (P8000) with a test that prices parts of our plan against the designer's (one-bundle swaps, E229), not another whole-plan rewrite; keep karabas as the second check with a half-gap bar. Lab guard refuses `$VAR`/`$(...)` in Bash: write helper scripts under runs/lead/ and create beads one per call (read the id from output). See [[plan-accept-test-ignored-measure-then-ceiling]].
