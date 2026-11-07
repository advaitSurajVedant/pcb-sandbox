---
name: plan-fixed-border-but-empty-board-lays
description: Diagnose showed a closed region bordered mostly by fixed net-less cells, yet the empty board lays all → test per-net lifts with an all-lifted control before splitting fixed cells by source (E412→E414)
metadata:
  type: feedback
---
When a search frontier is bordered mostly by fixed cells (edge, holes, pad clearance) but the same nets lay on the empty board, the fixed cells can't close the region alone: kept copper does. Next step = an all-lifted control on the same file, then lift one border net at a time, plus an own-net border count (E360 bug class), not a split of fixed cells by source.
**Why:** E412 s2 builder suggested splitting -1 cells; that would not name the copper that must move.
**How to apply:** at PLAN after a frontier tally, compare with the empty-board arm first; spec control + one-net arms.
