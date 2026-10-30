---
name: plan-swap-price-confounded-add-hole-control
description: One-bundle swap prices track the designer nets the swap drops as much as our vias (E229 PA 19.5/25, 16 nets 2.9 m dropped) → split with a hole control + flattened arm before any core change
metadata:
  type: project
---
E229 (10-30): swapping one of our bundles into the designer-all P8000 board priced the PA bus at 19.5 of a 25-open gap,
but each swap also drops the designer nets our copper clashes with (PA: 16 nets, 2892 mm), and price tracked dropped
copper (387 items → 19.5, 0 → 0-2) as well as our vias (24 vs designer 0). Builder refused to build the "one layer"
fix on that confound.

**Why:** a swap measures "our copper + re-routing what it pushes out"; without a control you can't blame the laying.
**How to apply:** when a swap/ablation price can come from collateral removal, spec in the same step a hole arm (same
nets removed, nothing of ours) and a minimal-change arm (our path flattened, 0 vias), 2 runs each, with a 3-way read
rule written before launch. Budget the build/launch/read as 3 steps (slot is usually held). See [[plan-ceiling-split-by-board-price-bundles-by-swap]].
