---
name: plan-designer-passes-swap-halves
description: Designer copper passes our gate (E473) but clashes split across lane and fan kinds → hybrid dry fits (designer half + our half) before copying a shape (E474)
metadata:
  type: feedback
---
When the designer's copper passes our gate and ours fails, read our clash split by kind before naming the part to copy. E473: 144 = lane-lane 52, fan-fan 40, fan-lane 27; my STATUS had said "mostly fans meet buses" (27 only). Copying fans alone would leave >= 52 clashes.
**Why:** a one-half copy repeats the E465-E472 loop; the hybrid (designer fans + our ribbon search, our fans + designer lanes) splits it in one no-job step.
**How to apply:** step 1 = gate fix (reuse E343 true-shape pad code, cut designer to bundle span) + two hybrids; GO rule names the pairs holding the mm gap (karabas J5-RN5, RN5-U6 ~380 of 457 mm). Related: [[plan-chain-loops-back-run-designer-through-gate]].
