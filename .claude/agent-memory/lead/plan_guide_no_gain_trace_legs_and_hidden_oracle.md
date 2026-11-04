---
name: plan-guide-no-gain-trace-legs-and-hidden-oracle
description: A designer-path guide barely helped our own bus search (E347 +.018), so the loss is mechanical; and the "plain" search arm still took designer layers and via spots, an oracle the real core lacks
metadata:
  type: feedback
---
When steering a search along the designer's own path adds almost nothing (E347: CP .308 vs SP .290, replay .590), the search is not choosing badly: trace each lost leg to a class (never tried, no path, rejected by the check, laid apart, removed later) before any fix (E348). Separately, check what the "plain" baseline arm still borrows from the designer: SP had the designer's layers and via spots, which the real router won't have, so measure a plain-rule arm (E349 SN) before building the core fix on SP.

**Why:** 11-04 PLAN almost opened the core fix on SP, whose .290 rests on designer layers/vias and whose legs break clearance (8/6/0/4).

**How to apply:** at PLAN, list the oracle inputs of every baseline arm (layers, via spots, plan, paths) and gate the core on an arm with none of them. Related: [[plan-oracle-gate-twice-final-bar]], [[plan-fold-core-baseline-into-learn-arm]].
